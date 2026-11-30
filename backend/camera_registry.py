"""Camera admission and durable video replay control."""
from datetime import timedelta
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select

from .access import principal_context
from .config import CAMERA_AREAS, get_local_now
from .db_models import CameraRegistration, VideoImport, Department, User, AuditEvent
from .duty_verification import moment


class CameraInput(BaseModel):
    department_id: int
    camera_area: str
    location: str = Field(min_length=1, max_length=200)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    direction: str = Field(min_length=1, max_length=100)
    permitted_users: list[str] = Field(min_length=1, max_length=100)
    active: bool = True
    expected_revision: int = Field(default=0, ge=0)


class CameraStore:
    def camera_records(self):
        with self._lock as session:
            return [dict(row.config, camera_id=row.camera_id, revision=row.revision)
                    for row in session.scalars(select(CameraRegistration).order_by(CameraRegistration.camera_id))]

    def register_camera(self, camera_id, body):
        if not camera_id.strip() or len(camera_id) > 100:
            raise HTTPException(422, "Camera ID must contain 1-100 characters")
        if body.camera_area not in CAMERA_AREAS:
            raise HTTPException(422, "Unknown camera area")
        with self._lock as session:
            if not session.get(Department, body.department_id):
                raise HTTPException(422, "Select an existing department")
            emails = sorted(set(email.strip().lower() for email in body.permitted_users))
            users = list(session.scalars(select(User).where(User.email.in_(emails), User.active.is_(True), User.role == "Administrator")))
            if len(users) != len(emails):
                raise HTTPException(422, "Permitted users must be active administrator accounts")
            row = session.get(CameraRegistration, camera_id)
            if (row.revision if row else 0) != body.expected_revision:
                raise HTTPException(409, "Camera changed; reload before saving")
            before = dict(row.config) if row else None
            if not row:
                row = CameraRegistration(camera_id=camera_id, revision=0, config={})
                session.add(row)
            row.revision += 1
            row.config = body.model_dump(exclude={"expected_revision"}) | {"permitted_users": emails}
            session.add(AuditEvent(occurred_at=get_local_now(), actor=(principal_context.get() or {}).get("sub", "unknown"),
                action="CAMERA_REGISTERED", entity=camera_id, department_id=body.department_id,
                details={"before": before, "after": row.config, "revision": row.revision}))
            return dict(row.config, camera_id=camera_id, revision=row.revision)

    def admit_camera(self, camera_id, camera_area):
        with self._lock as session:
            row = session.get(CameraRegistration, camera_id)
            principal = principal_context.get() or {}
            if not row or not row.config["active"] or principal.get("sub", "").lower() not in row.config["permitted_users"]:
                raise HTTPException(403, "Camera is unregistered, inactive, or unavailable to this account")
            if row.config["camera_area"] != camera_area:
                raise HTTPException(422, "Camera area does not match its registration")
            return dict(row.config, camera_id=camera_id, revision=row.revision)

    def claim_video(self, digest, contract):
        with self._lock as session:
            row = session.get(VideoImport, digest)
            now = get_local_now()
            if row:
                if row.contract != contract:
                    raise HTTPException(409, "This video was already submitted with different camera or analysis settings")
                if row.status == "COMPLETE":
                    return {"result": row.result}
                if row.status == "PROCESSING" and moment(row.lease_until) > now:
                    raise HTTPException(409, "This video is processing; retry after the current request or its 10-minute lease")
            else:
                row = VideoImport(digest=digest, contract=contract, frames={}, result={}, status="PROCESSING")
                session.add(row)
            row.status, row.token = "PROCESSING", uuid4().hex
            row.lease_until = now + timedelta(minutes=10)
            return {"token": row.token, "frames": dict(row.frames)}

    def finish_video(self, digest, token, result=None):
        with self._lock as session:
            row = session.get(VideoImport, digest)
            if row.token != token:
                raise HTTPException(409, "Video processing lease was replaced")
            row.status = "COMPLETE" if result is not None else "FAILED"
            row.result = result or {}


def create_camera_router(provider):
    router = APIRouter(prefix="/api/camera-registry", tags=["Camera registry"])

    @router.get("")
    def cameras():
        return provider().camera_records()

    @router.put("/{camera_id}")
    def save(camera_id: str, body: CameraInput):
        return provider().register_camera(camera_id.strip(), body)

    return router
