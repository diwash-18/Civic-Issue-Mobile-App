from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.schemas.analytics import (
    DashboardResponse,
    HotspotListResponse,
    HotspotResponse,
)
from app.services.analytics_service import AnalyticsService


router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/summary", response_model=DashboardResponse)
def dashboard(
    db: Annotated[Session, Depends(get_db)],
    user=Depends(require_roles("OFFICER", "ADMIN")),
):
    return DashboardResponse.model_validate(AnalyticsService(db).dashboard())


@router.get("/hotspots", response_model=HotspotListResponse)
def hotspots(
    db: Annotated[Session, Depends(get_db)],
    user=Depends(require_roles("OFFICER", "ADMIN")),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    items = AnalyticsService(db).hotspots()
    page_items = items[(page - 1) * page_size:page * page_size]
    return HotspotListResponse(
        items=[HotspotResponse.model_validate(item) for item in page_items],
        page=page,
        page_size=page_size,
        total=len(items),
    )
