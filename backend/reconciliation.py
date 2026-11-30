"""Append-only source-change reviews; original observations and issued PDFs survive."""
from copy import deepcopy
import hashlib
import json
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select

from .auth import require_roles
from .db_records import normalized
from .config import get_local_now
from .db_models import (SourceReassessment, SourceReassessmentReview, Sighting, Vehicle,
                        VimsSource, VimsSyncRun, DutyCoverage, AuditEvent)
from .duty_verification import moment, merge_duty


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


class Resolution(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    basis_digest: str
    decision: Literal["KEEP_ORIGINAL", "REQUEST_CORRECTION"]
    notes: str = Field(min_length=20, max_length=2000)


class ReconciliationStore:
    def _source_basis(self, session, sighting):
        vehicle = session.get(Vehicle, sighting.vehicle_id)
        if vehicle is None or vehicle.vims_source_id is None:
            return None
        source = session.get(VimsSource, vehicle.vims_source_id)
        coverage = session.scalar(select(DutyCoverage).where(DutyCoverage.source_id == source.id))
        return {"source_id": source.id, "source": source.name, "revision": source.revision,
                "vehicle_id": vehicle.id, "vehicle_external_id": vehicle.vims_external_id,
                "coverage": {"revision": coverage.source_revision, "from": moment(coverage.valid_from).isoformat(),
                    "until": moment(coverage.valid_until).isoformat(), "max_age_hours": coverage.max_age_hours,
                    "confirmed_at": moment(coverage.confirmed_at).isoformat()} if coverage else None,
                "original_digest": digest({"payload": sighting.payload, "status": sighting.status,
                    "observed_at": moment(sighting.observed_at).isoformat() if sighting.observed_at else None,
                    "department_id": sighting.department_id})}

    def _queue_source_reassessments(self, session, source_id, trigger, actor):
        vehicles = select(Vehicle.id).where(Vehicle.vims_source_id == source_id)
        for sighting in list(session.scalars(select(Sighting).where(Sighting.vehicle_id.in_(vehicles)))):
            basis = self._source_basis(session, sighting)
            key = digest(basis)
            if session.scalar(select(SourceReassessment.id).where(SourceReassessment.sighting_id == sighting.id,
                                                                  SourceReassessment.basis_digest == key)):
                continue
            original = deepcopy(sighting.payload)
            vehicle = session.get(Vehicle, sighting.vehicle_id)
            # The capture-time evaluator deliberately does not reinterpret late exports as facts known then.
            duty = self.verify_vehicle_duty(vehicle.plate_number, sighting.observed_at,
                    original.get("camera_area", "")) if sighting.observed_at else None
            base = original.get("base_compliance")
            candidate = merge_duty(base, duty) if base and duty else {
                "status": "REVIEW_REQUIRED", "decision_reason": "Historical decision basis is incomplete", "rules": []}
            # Find later source changes for this stable vehicle/assignment identity only.
            runs = list(session.scalars(select(VimsSyncRun).where(VimsSyncRun.source_id == source_id,
                VimsSyncRun.status == "APPLIED").order_by(VimsSyncRun.id)))
            assignments = {change["external_id"] for run in runs for change in run.changes
                if change["kind"] == "assignments" and any((change.get(k) or {}).get("vehicle_external_id") == vehicle.vims_external_id for k in ("before", "after"))}
            later = []
            for run in runs:
                original_run = (original.get("duty_verification") or {}).get("source_run_id", 0)
                if run.id <= original_run and sighting.observed_at and moment(run.exported_at) <= moment(sighting.observed_at):
                    continue
                for change in run.changes:
                    relevant = (change["kind"] == "vehicles" and change["external_id"] == vehicle.vims_external_id or
                        change["kind"] == "assignments" and change["external_id"] in assignments or
                        change["kind"] == "duty_slips" and any((change.get(k) or {}).get("assignment_external_id") in assignments for k in ("before", "after")))
                    if relevant:
                        # Preserve applicability dates/status, not other departments' personal source records.
                        fields = {"valid_from", "valid_until", "status", "active", "authorized_areas", "duty_schedule", "purpose", "destination"}
                        later.append({"run_id": run.id, "exported_at": moment(run.exported_at).isoformat(),
                            "learned_at": moment(run.occurred_at).isoformat(), "kind": change["kind"],
                            "external_id": change["external_id"], **{k: {f: v for f, v in (change.get(k) or {}).items() if f in fields} for k in ("before", "after")}})
            row = SourceReassessment(sighting_id=sighting.id, vehicle_id=sighting.vehicle_id,
                department_id=sighting.department_id, source_id=source_id, basis_digest=key,
                recorded_at=get_local_now(), snapshot={"basis": basis, "trigger": trigger,
                    "original": original, "candidate": candidate, "later_changes": later,
                    "evaluation_version": "historical-source-review-v1",
                    "explanation": "Historical recheck plus later changes for officer review; no retrospective legal conclusion or automatic rewrite."})
            session.add(row)
            session.add(AuditEvent(occurred_at=get_local_now(), actor=actor, action="SOURCE_REASSESSMENT_QUEUED",
                entity=str(sighting.id), department_id=sighting.department_id,
                details={"basis_digest": key, "source_revision": basis["revision"], "trigger": trigger}))

    def _reassessment_detail(self, session, row):
        review = session.scalar(select(SourceReassessmentReview).where(SourceReassessmentReview.reassessment_id == row.id))
        sighting = session.get(Sighting, row.sighting_id)
        stale = not sighting or digest(self._source_basis(session, sighting)) != row.basis_digest
        return {"id": row.id, "sighting_id": row.sighting_id, "basis_digest": row.basis_digest,
            "recorded_at": moment(row.recorded_at).isoformat(), "stale": stale,
            "status": review.decision if review else "PENDING", "snapshot": row.snapshot,
            "review": {"actor": review.actor, "notes": review.notes, "at": moment(review.recorded_at).isoformat()} if review else None}

    def source_reassessments(self, pending=True, limit=50, offset=0):
        with self._lock as session:
            latest = {}
            for row in session.scalars(select(SourceReassessment).order_by(SourceReassessment.id.desc())):
                if row.sighting_id not in latest:
                    latest[row.sighting_id] = row
            rows = [self._reassessment_detail(session, row) for row in latest.values()]
            if pending:
                rows = [row for row in rows if row["status"] != "KEEP_ORIGINAL" or row["stale"]]
            return {"total": len(rows), "items": rows[offset:offset + limit]}

    def source_reassessment_history(self, sighting_id):
        with self._lock as session:
            return [self._reassessment_detail(session, row) for row in session.scalars(select(SourceReassessment)
                .where(SourceReassessment.sighting_id == sighting_id).order_by(SourceReassessment.id))]

    def review_source_reassessment(self, identifier, body, actor):
        with self._lock as session:
            row = session.get(SourceReassessment, identifier)
            if row is None:
                raise LookupError("Source reassessment not found")
            detail = self._reassessment_detail(session, row)
            if detail["stale"] or row.basis_digest != body.basis_digest:
                raise ValueError("Source or observation changed; review the latest reassessment")
            if detail["review"]:
                raise ValueError("This reassessment already has an immutable decision")
            session.add(SourceReassessmentReview(reassessment_id=row.id, department_id=row.department_id,
                vehicle_id=row.vehicle_id, actor=actor, recorded_at=get_local_now(), decision=body.decision, notes=body.notes))
            session.add(AuditEvent(occurred_at=get_local_now(), actor=actor, action="SOURCE_REASSESSMENT_REVIEWED",
                entity=str(row.id), department_id=row.department_id, details=body.model_dump()))
            session.flush()
            return self._reassessment_detail(session, row)

    def source_review_context(self, session, sightings):
        result = []
        for sighting in sightings:
            row = session.scalar(select(SourceReassessment).where(SourceReassessment.sighting_id == sighting.id)
                                 .order_by(SourceReassessment.id.desc()).limit(1))
            if row:
                detail = self._reassessment_detail(session, row)
                result.append({"id": row.id, "basis_digest": row.basis_digest,
                    "status": detail["status"], "stale": detail["stale"], "review": detail["review"]})
        return result

    def assert_vehicle_source_reviews_clear(self, plate):
        with self._lock as session:
            vehicle = session.scalar(select(Vehicle).where(Vehicle.normalized_plate == normalized(plate)))
            if vehicle:
                self.assert_source_reviews_clear(session, list(session.scalars(select(Sighting).where(Sighting.vehicle_id == vehicle.id))))

    def assert_source_reviews_clear(self, session, sightings):
        if any(row["stale"] or row["status"] != "KEEP_ORIGINAL" for row in self.source_review_context(session, sightings)):
            raise ValueError("Source correction review is unresolved; review authorization changes before formal action")


def create_reconciliation_router(provider):
    router = APIRouter(prefix="/api/source-reassessments", tags=["Source correction reviews"])

    @router.get("")
    def queue(pending: bool = True, limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)):
        return provider().source_reassessments(pending, limit, offset)

    @router.get("/history/{sighting_id}")
    def history(sighting_id: int):
        return provider().source_reassessment_history(sighting_id)

    @router.post("/{identifier}/review")
    def review(identifier: int, body: Resolution, principal=Depends(require_roles("Administrator", "Supervisory Officer"))):
        try:
            return provider().review_source_reassessment(identifier, body, principal["sub"])
        except LookupError as exc:
            raise HTTPException(404, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc

    return router
