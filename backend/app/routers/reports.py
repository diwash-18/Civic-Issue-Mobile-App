from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.dependencies import require_roles
from app.schemas.reports import (
    CategoryResponse,
    FeedbackRequest,
    FeedbackResponse,
    InformationReplyRequest,
    ReportAttachmentResponse,
    ReportCreateRequest,
    ReportDetailResponse,
    ReportHistoryResponse,
    ReportListResponse,
    ReportResponse,
    SupportResponse,
    WardResponse,
)
from app.schemas.officer import AssignmentRequest, DepartmentResponse, PriorityRequest, StaffResponse, StatusChangeRequest
from app.schemas.staff import StaffStatusRequest
from app.schemas.notifications import NotificationListResponse, NotificationResponse
from app.models import ReportAttachment
from app.services.report_service import ReportError, ReportService


router = APIRouter(tags=["citizen reports"])


def raise_report_error(error: ReportError):
    raise HTTPException(status_code=error.status_code, detail={"code": error.code, "message": error.message})


@router.get("/api/v1/wards", response_model=list[WardResponse])
def wards(db: Annotated[Session, Depends(get_db)], user=Depends(get_current_user)):
    return [WardResponse.model_validate(row) for row in ReportService(db).list_wards()]


@router.get("/api/v1/categories", response_model=list[CategoryResponse])
def categories(db: Annotated[Session, Depends(get_db)], user=Depends(get_current_user)):
    return [CategoryResponse.model_validate(row) for row in ReportService(db).list_categories()]


@router.post("/api/v1/reports", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def create_report(payload: ReportCreateRequest, db: Annotated[Session, Depends(get_db)], user=Depends(get_current_user)):
    try:
        report = ReportService(db).create(user, payload)
        return ReportResponse.model_validate(report)
    except ReportError as error:
        raise_report_error(error)


@router.get("/api/v1/reports", response_model=ReportListResponse)
def list_reports(
    db: Annotated[Session, Depends(get_db)],
    user=Depends(get_current_user),
    status_filter: Annotated[str | None, Query(alias="status")] = None,
    ward: int | None = None,
    category: int | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 20,
):
    page = max(page, 1)
    page_size = min(max(page_size, 1), 100)
    citizen_id = user.id if user.role == "CITIZEN" else None
    items, total = ReportService(db).repo.list_reports(
        citizen_id=citizen_id,
        ward_id=ward,
        category_id=category,
        status=status_filter,
        search=search,
        page=page,
        page_size=page_size,
    )
    return ReportListResponse(
        items=[ReportResponse.model_validate(row) for row in items],
        page=page,
        page_size=page_size,
        total=total,
    )


@router.get("/api/v1/reports/{report_id}", response_model=ReportDetailResponse)
def report_detail(report_id: int, db: Annotated[Session, Depends(get_db)], user=Depends(get_current_user)):
    service = ReportService(db)
    try:
        report = service.get_owned_or_visible(report_id, user)
    except ReportError as error:
        raise_report_error(error)
    return ReportDetailResponse(
        **ReportResponse.model_validate(report).model_dump(),
        attachments=[ReportAttachmentResponse.model_validate(row) for row in service.repo.attachments(report.id)],
        history=[ReportHistoryResponse.model_validate(row) for row in service.repo.history(report.id)],
        support_count=service.repo.count_supports(report.id),
        supported_by_me=service.repo.get_support(report.id, user.id) is not None,
    )


@router.post("/api/v1/reports/{report_id}/attachments", response_model=ReportAttachmentResponse)
async def upload_attachment(
    report_id: int,
    file: Annotated[UploadFile, File(...)],
    db: Annotated[Session, Depends(get_db)],
    user=Depends(get_current_user),
):
    try:
        attachment = ReportService(db).upload_photo(report_id, user, file)
        db.commit()
        db.refresh(attachment)
        return ReportAttachmentResponse.model_validate(attachment)
    except ReportError as error:
        raise_report_error(error)


@router.post("/api/v1/reports/{report_id}/support", response_model=SupportResponse)
def toggle_support(report_id: int, db: Annotated[Session, Depends(get_db)], user=Depends(get_current_user)):
    try:
        supported, count = ReportService(db).toggle_support(report_id, user)
        return SupportResponse(supported=supported, support_count=count)
    except ReportError as error:
        raise_report_error(error)


@router.post("/api/v1/reports/{report_id}/reply", response_model=ReportResponse)
def reply_information(
    report_id: int,
    payload: InformationReplyRequest,
    db: Annotated[Session, Depends(get_db)],
    user=Depends(get_current_user),
):
    try:
        return ReportResponse.model_validate(ReportService(db).reply_to_information(report_id, user, payload.reply))
    except ReportError as error:
        raise_report_error(error)


@router.post("/api/v1/reports/{report_id}/reopen", response_model=ReportResponse)
def reopen_report(report_id: int, db: Annotated[Session, Depends(get_db)], user=Depends(get_current_user)):
    try:
        return ReportResponse.model_validate(ReportService(db).reopen(report_id, user))
    except ReportError as error:
        raise_report_error(error)


@router.post("/api/v1/reports/{report_id}/feedback", response_model=FeedbackResponse)
def submit_feedback(
    report_id: int,
    payload: FeedbackRequest,
    db: Annotated[Session, Depends(get_db)],
    user=Depends(get_current_user),
):
    try:
        feedback = ReportService(db).feedback(report_id, user, payload.rating, payload.comment)
        return FeedbackResponse.model_validate(feedback)
    except ReportError as error:
        raise_report_error(error)


@router.patch("/api/v1/reports/{report_id}/status", response_model=ReportResponse)
def change_report_status(
    report_id: int,
    payload: StatusChangeRequest,
    db: Annotated[Session, Depends(get_db)],
    user=Depends(require_roles("OFFICER")),
):
    try:
        report = ReportService(db).change_status(report_id, user, payload.status, payload.remark)
        return ReportResponse.model_validate(report)
    except ReportError as error:
        raise_report_error(error)


@router.patch("/api/v1/reports/{report_id}/priority", response_model=ReportResponse)
def override_report_priority(
    report_id: int,
    payload: PriorityRequest,
    db: Annotated[Session, Depends(get_db)],
    user=Depends(require_roles("OFFICER")),
):
    try:
        report = ReportService(db).override_priority(report_id, user, payload.priority)
        return ReportResponse.model_validate(report)
    except ReportError as error:
        raise_report_error(error)


@router.post("/api/v1/reports/{report_id}/assign", response_model=ReportResponse)
def assign_report(
    report_id: int,
    payload: AssignmentRequest,
    db: Annotated[Session, Depends(get_db)],
    user=Depends(require_roles("OFFICER")),
):
    try:
        report = ReportService(db).assign(report_id, user, payload.department_id, payload.staff_id, payload.note)
        return ReportResponse.model_validate(report)
    except ReportError as error:
        raise_report_error(error)


@router.get("/api/v1/departments", response_model=list[DepartmentResponse])
def officer_departments(
    db: Annotated[Session, Depends(get_db)],
    user=Depends(require_roles("OFFICER", "ADMIN")),
):
    return [DepartmentResponse.model_validate(row) for row in ReportService(db).list_departments()]


@router.get("/api/v1/departments/{department_id}/staff", response_model=list[StaffResponse])
def department_staff(
    department_id: int,
    db: Annotated[Session, Depends(get_db)],
    user=Depends(require_roles("OFFICER", "ADMIN")),
):
    return [StaffResponse.model_validate(row) for row in ReportService(db).list_staff(department_id)]


@router.get("/api/v1/staff/tasks", response_model=ReportListResponse)
def staff_tasks(
    db: Annotated[Session, Depends(get_db)],
    user=Depends(require_roles("STAFF")),
    page: int = 1,
    page_size: int = 20,
):
    service = ReportService(db)
    try:
        items = service.list_staff_tasks(user)
    except ReportError as error:
        raise_report_error(error)
    page = max(page, 1)
    page_size = min(max(page_size, 1), 100)
    start = (page - 1) * page_size
    paged = items[start:start + page_size]
    return ReportListResponse(
        items=[ReportResponse.model_validate(row) for row in paged],
        page=page,
        page_size=page_size,
        total=len(items),
    )


@router.patch("/api/v1/staff/reports/{report_id}/status", response_model=ReportResponse)
def staff_change_status(
    report_id: int,
    payload: StaffStatusRequest,
    db: Annotated[Session, Depends(get_db)],
    user=Depends(require_roles("STAFF")),
):
    try:
        report = ReportService(db).staff_change_status(report_id, user, payload.status, payload.remark)
        return ReportResponse.model_validate(report)
    except ReportError as error:
        raise_report_error(error)


@router.post("/api/v1/staff/reports/{report_id}/proof", response_model=ReportAttachmentResponse)
async def upload_proof(
    report_id: int,
    file: Annotated[UploadFile, File(...)],
    db: Annotated[Session, Depends(get_db)],
    user=Depends(require_roles("STAFF")),
):
    service = ReportService(db)
    report = service.repo.get_report(report_id)
    if report is None:
        raise_report_error(ReportError(404, "REPORT_NOT_FOUND", "Report was not found"))
    if service.repo.staff_assignment(report_id, user.id) is None:
        raise_report_error(ReportError(403, "STAFF_ASSIGNMENT_FORBIDDEN", "This task is not assigned to you"))
    try:
        allowed = {"image/jpeg", "image/png"}
        if file.content_type not in allowed:
            raise_report_error(ReportError(415, "ATTACHMENT_INVALID_TYPE", "Only JPG and PNG images are allowed"))
        data = file.file.read()
        if len(data) > 5 * 1024 * 1024:
            raise_report_error(ReportError(413, "ATTACHMENT_TOO_LARGE", "Each photo must be 5 MB or less"))
        import io
        from PIL import Image
        try:
            image = Image.open(io.BytesIO(data))
            image.verify()
        except Exception:
            raise_report_error(ReportError(400, "ATTACHMENT_INVALID_IMAGE", "The uploaded file is not a valid image"))
        from pathlib import Path
        from uuid import uuid4
        upload_dir = Path(__file__).resolve().parents[2] / "uploads"
        upload_dir.mkdir(parents=True, exist_ok=True)
        image_format = "JPEG" if file.content_type == "image/jpeg" else "PNG"
        filename = f"{uuid4().hex}{'.jpg' if image_format == 'JPEG' else '.png'}"
        target = upload_dir / filename
        image = Image.open(io.BytesIO(data))
        image.save(target, format=image_format)
        attachment = ReportAttachment(
            report_id=report_id,
            uploaded_by=user.id,
            file_path=str(target.relative_to(Path(__file__).resolve().parents[2])),
            mime_type=file.content_type,
            size_bytes=len(data),
            kind="AFTER",
            created_at=__import__("datetime").datetime.now(__import__("datetime").timezone.utc),
        )
        db.add(attachment)
        db.commit()
        db.refresh(attachment)
        return ReportAttachmentResponse.model_validate(attachment)
    except ReportError as error:
        raise_report_error(error)


@router.get("/api/v1/notifications", response_model=NotificationListResponse)
def notifications(
    db: Annotated[Session, Depends(get_db)],
    user=Depends(get_current_user),
    page: int = 1,
    page_size: int = 20,
):
    page = max(page, 1)
    page_size = min(max(page_size, 1), 100)
    items, total, unread = ReportService(db).notifications(user, page, page_size)
    return NotificationListResponse(
        items=[NotificationResponse.model_validate(row) for row in items],
        unread_count=unread,
        page=page,
        page_size=page_size,
        total=total,
    )


@router.patch("/api/v1/notifications/{notification_id}", response_model=NotificationResponse)
def mark_notification(
    notification_id: int,
    db: Annotated[Session, Depends(get_db)],
    user=Depends(get_current_user),
):
    try:
        notification = ReportService(db).mark_notification_read(notification_id, user)
        return NotificationResponse.model_validate(notification)
    except ReportError as error:
        raise_report_error(error)
