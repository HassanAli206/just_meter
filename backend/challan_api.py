from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field

from .auth import require_principal, require_roles
from .challan_store import STATES


class DraftRequest(BaseModel):
    vehicle_id: int = Field(gt=0)


class ChallanActionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    action: Literal["approve", "reject", "issue", "appeal", "uphold", "cancel", "amend", "reopen"]
    expected_version: int = Field(ge=1)
    notes: str = Field(min_length=10, max_length=2000)
    fine_amount: int | None = Field(None, ge=0, le=1000000)
    review_fingerprint: str | None = Field(None, min_length=64, max_length=64)


class IncidentCreateRequest(BaseModel):
    sighting_ids: list[int] = Field(min_length=1, max_length=50)


class IncidentDecisionRequest(BaseModel):
    decision: Literal["CONFIRMED", "DISMISSED"]
    expected_version: int = Field(ge=1)
    reason: str = Field(min_length=10, max_length=2000)


def create_challan_router(get_store):
    router = APIRouter(prefix="/api/challans", tags=["Digital challan"], dependencies=[Depends(require_principal)])

    def call(operation, *args):
        try:
            return operation(*args)
        except LookupError as exc:
            raise HTTPException(404, str(exc)) from exc
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc

    @router.get("")
    def listing(status: str | None = None, vehicle_id: int | None = Query(None, gt=0),
                limit: int = Query(30, ge=1, le=100), offset: int = Query(0, ge=0)):
        if status and status not in STATES:
            raise HTTPException(422, "Unknown challan status")
        return get_store().list_challans(status, vehicle_id, limit, offset)

    @router.get("/incidents")
    def incidents(status: str | None = None, limit: int = Query(50, ge=1, le=100),
                  offset: int = Query(0, ge=0)):
        if status and status not in {"PENDING", "CONFIRMED", "DISMISSED"}:
            raise HTTPException(422, "Unknown incident status")
        return get_store().list_incidents(status, limit, offset)

    @router.post("/incidents")
    def create_incident(body: IncidentCreateRequest, principal=Depends(require_roles("Administrator", "Transport Officer", "Supervisory Officer"))):
        return call(get_store().create_incident, body.sighting_ids, principal["sub"])

    @router.post("/incidents/{incident_id}/decision")
    def decide_incident(incident_id: int, body: IncidentDecisionRequest,
                        principal=Depends(require_roles("Administrator", "Supervisory Officer"))):
        return call(get_store().decide_incident, incident_id, body.decision, body.expected_version,
                    body.reason, principal["sub"])

    @router.post("")
    def create(body: DraftRequest, principal=Depends(require_roles("Administrator", "Transport Officer", "Supervisory Officer"))):
        return call(get_store().create_challan_draft, body.vehicle_id, principal["sub"])

    @router.get("/{case_id}")
    def detail(case_id: int):
        result = get_store().challan_detail(case_id)
        if result is None:
            raise HTTPException(404, "Challan not found")
        return result

    @router.post("/{case_id}/actions")
    def action(case_id: int, body: ChallanActionRequest, principal=Depends(require_principal)):
        return call(get_store().challan_action, case_id, body, principal)

    @router.get("/{case_id}/pdf")
    def document(case_id: int):
        reference, data = call(get_store().challan_document, case_id)
        return Response(data, media_type="application/pdf", headers={
            "Content-Disposition": f'inline; filename="{reference}.pdf"', "Cache-Control": "private, no-store"})

    return router
