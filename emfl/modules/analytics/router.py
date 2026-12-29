from fastapi import APIRouter

router = APIRouter(tags=["analytics"])


@router.get("/api/analytics/status")
def analytics_status() -> dict:
    return {"module": "analytics", "status": "scaffold", "items": []}
