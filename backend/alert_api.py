"""Department-scoped supervisory alert history and acknowledgment."""
from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field


class RetryRequest(BaseModel):
    note: str = Field(min_length=10, max_length=500)


def create_alert_router(get_store):
    router = APIRouter(prefix="/api/alerts", tags=["supervisory alerts"])

    @router.get("")
    def list_alerts(status: str = "ALL", limit: int = Query(100, ge=1, le=200),
                    offset: int = Query(0, ge=0, le=10000)):
        if status not in {"ALL", "QUEUED", "SENDING", "SENT", "RETRY", "BLOCKED", "UNCERTAIN", "SUPPRESSED"}:
            raise HTTPException(400, "Invalid alert status")
        return get_store().list_supervisory_alerts(status, limit, offset)

    @router.patch("/{alert_id}/acknowledge")
    def acknowledge(alert_id: int, request: Request):
        principal = request.state.principal
        result = get_store().acknowledge_supervisory_alert(alert_id, principal["sub"], principal["role"])
        if result is None:
            raise HTTPException(404, "Alert not found")
        return result

    @router.post("/{alert_id}/retry")
    def retry(alert_id: int, body: RetryRequest, request: Request):
        try:
            result = get_store().retry_supervisory_alert(alert_id, request.state.principal["sub"], body.note)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
        if result is None:
            raise HTTPException(404, "Alert not found")
        return result

    return router
