from pydantic import BaseModel


class CountItem(BaseModel):
    label: str
    count: int


class DashboardSummaryResponse(BaseModel):
    total_reports: int
    submitted: int
    in_progress: int
    resolved: int
    closed: int
    rejected: int
    average_resolution_hours: float | None
    resolution_rate: float
    overdue_count: int


class DashboardResponse(BaseModel):
    summary: DashboardSummaryResponse
    by_category: list[CountItem]
    by_ward: list[CountItem]
    by_status: list[CountItem]
    monthly_trend: list[CountItem]
    three_month_forecast: int


class HotspotResponse(BaseModel):
    cluster_id: int
    center_lat: float
    center_lon: float
    report_count: int
    top_category_id: int | None
    report_ids: list[int]


class HotspotListResponse(BaseModel):
    items: list[HotspotResponse]
    page: int
    page_size: int
    total: int
