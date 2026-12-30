from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


ReportStatus = Literal["SUBMITTED","UNDER_REVIEW","NEEDS_INFORMATION","ASSIGNED","IN_PROGRESS","ON_HOLD","RESOLVED","CLOSED","REJECTED","REOPENED"]
PriorityLevel = Literal["LOW","MEDIUM","HIGH"]


class WardResponse(BaseModel):
    id: int
    municipality: str
    ward_no: int
    name: str
    model_config = {"from_attributes": True}


class CategoryResponse(BaseModel):
    id: int
    name: str
    severity: int
    sla_hours: int | None
    model_config = {"from_attributes": True}


class ReportCreateRequest(BaseModel):
    category_id: int = Field(gt=0)
    ward_id: int = Field(gt=0)
    title: str = Field(min_length=5, max_length=150)
    description: str = Field(min_length=10, max_length=5000)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    address: str | None = Field(default=None, max_length=255)
    near_sensitive: bool = False


class ReportAttachmentResponse(BaseModel):
    id: int
    file_path: str
    mime_type: str
    size_bytes: int
    kind: Literal["BEFORE","AFTER"]
    created_at: datetime
    model_config = {"from_attributes": True}


class ReportHistoryResponse(BaseModel):
    id: int
    old_status: str
    new_status: str
    changed_by: int
    remark: str | None
    changed_at: datetime
    model_config = {"from_attributes": True}


class ReportResponse(BaseModel):
    id: int
    ref_code: str
    citizen_id: int
    category_id: int
    ward_id: int
    title: str
    description: str
    latitude: Decimal
    longitude: Decimal
    address: str | None
    status: ReportStatus
    priority: PriorityLevel | None
    suggested_priority: PriorityLevel | None
    near_sensitive: bool
    due_at: datetime | None
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None
    model_config = {"from_attributes": True}


class DuplicateCandidateResponse(BaseModel):
    report_id: int
    ref_code: str
    title: str
    status: ReportStatus
    category_id: int
    ward_id: int
    latitude: float
    longitude: float
    similarity: float
    distance_m: float


class ReportDetailResponse(ReportResponse):
    attachments: list[ReportAttachmentResponse] = []
    history: list[ReportHistoryResponse] = []
    support_count: int = 0
    supported_by_me: bool = False
    possible_duplicates: list[DuplicateCandidateResponse] = []


class ReportListResponse(BaseModel):
    items: list[ReportResponse]
    page: int
    page_size: int
    total: int


class SupportResponse(BaseModel):
    supported: bool
    support_count: int


class FeedbackRequest(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=1000)


class FeedbackResponse(BaseModel):
    id: int
    report_id: int
    rating: int
    comment: str | None
    created_at: datetime
    model_config = {"from_attributes": True}


class InformationReplyRequest(BaseModel):
    reply: str = Field(min_length=2, max_length=2000)


class DuplicateCheckRequest(BaseModel):
    category_id: int = Field(gt=0)
    title: str = Field(min_length=5, max_length=150)
    description: str = Field(min_length=10, max_length=5000)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class DuplicateCheckResponse(BaseModel):
    candidates: list[DuplicateCandidateResponse]
    threshold: float


class DuplicateDecisionRequest(BaseModel):
    matched_id: int = Field(gt=0)
    decision: Literal["CONFIRMED", "DISMISSED"]
