from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from PIL import Image
from sqlalchemy.orm import Session

from app.models import (
    CivicReport,
    IssueCategory,
    Notification,
    ReportAttachment,
    ReportFeedback,
    ReportStatusHistory,
    ReportSupport,
)
from app.repositories.report_repository import ReportRepository


class ReportError(Exception):
    def __init__(self, status_code: int, code: str, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message


class ReportService:
    def __init__(self, session: Session):
        self.session = session
        self.repo = ReportRepository(session)

    def list_wards(self):
        return self.repo.list_wards()

    def list_categories(self):
        return self.repo.list_categories()

    def create(self, user, data) -> CivicReport:
        if user.role != "CITIZEN":
            raise ReportError(403, "REPORT_CITIZEN_ONLY", "Only citizens can submit reports")
        now = datetime.now(timezone.utc)
        day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        if self.repo.count_today(user.id, day_start) >= 10:
            raise ReportError(429, "REPORT_DAILY_LIMIT", "You may submit at most 10 reports per day")
        category = self.repo.get_category(data.category_id)
        ward = self.repo.get_ward(data.ward_id)
        if category is None or not category.is_active:
            raise ReportError(404, "CATEGORY_NOT_FOUND", "Category was not found")
        if ward is None:
            raise ReportError(404, "WARD_NOT_FOUND", "Ward was not found")

        ref_code = self._next_ref_code(now.year)
        suggested_priority = "HIGH" if category.severity == 3 else "MEDIUM" if category.severity == 2 else "LOW"
        due_at = now + timedelta(hours=category.sla_hours or 72)
        report = CivicReport(
            ref_code=ref_code,
            citizen_id=user.id,
            category_id=category.id,
            ward_id=ward.id,
            title=data.title.strip(),
            description=data.description.strip(),
            latitude=data.latitude,
            longitude=data.longitude,
            address=data.address.strip() if data.address else None,
            status="SUBMITTED",
            priority=suggested_priority,
            suggested_priority=suggested_priority,
            near_sensitive=data.near_sensitive,
            due_at=due_at,
            created_at=now,
            updated_at=now,
        )
        self.repo.add(report)
        self.repo.add_history(ReportStatusHistory(
            report_id=report.id,
            old_status="SUBMITTED",
            new_status="SUBMITTED",
            changed_by=user.id,
            remark="Report submitted",
            changed_at=now,
        ))
        self.session.commit()
        self.session.refresh(report)
        return report

    def _next_ref_code(self, year: int) -> str:
        latest = self.session.query(CivicReport).filter(CivicReport.ref_code.like(f"CIV-{year}-%")).order_by(CivicReport.id.desc()).first()
        next_number = 1
        if latest:
            try:
                next_number = int(latest.ref_code.rsplit("-", 1)[1]) + 1
            except (TypeError, ValueError):
                next_number = 1
        return f"CIV-{year}-{next_number:06d}"

    def get_owned_or_visible(self, report_id: int, user) -> CivicReport:
        report = self.repo.get_report(report_id)
        if report is None:
            raise ReportError(404, "REPORT_NOT_FOUND", "Report was not found")
        if user.role == "CITIZEN" and report.citizen_id != user.id:
            raise ReportError(403, "REPORT_FORBIDDEN", "You cannot view another citizen's report")
        if user.role == "STAFF":
            assignment = self.session.query(type(report)).first()
        return report

    def can_support(self, report: CivicReport) -> bool:
        return report.status not in {"CLOSED", "REJECTED"}

    def toggle_support(self, report_id: int, user) -> tuple[bool, int]:
        report = self.repo.get_report(report_id)
        if report is None:
            raise ReportError(404, "REPORT_NOT_FOUND", "Report was not found")
        if user.role != "CITIZEN":
            raise ReportError(403, "REPORT_CITIZEN_ONLY", "Only citizens can support reports")
        if not self.can_support(report):
            raise ReportError(409, "REPORT_SUPPORT_CLOSED", "Closed or rejected reports cannot receive support")
        existing = self.repo.get_support(report_id, user.id)
        if existing:
            self.repo.remove_support(existing)
            supported = False
        else:
            self.repo.add_support(ReportSupport(report_id=report_id, user_id=user.id, created_at=datetime.now(timezone.utc)))
            supported = True
        self.session.commit()
        return supported, self.repo.count_supports(report_id)

    def reply_to_information(self, report_id: int, user, reply: str) -> CivicReport:
        report = self.get_owned_or_visible(report_id, user)
        if report.status != "NEEDS_INFORMATION":
            raise ReportError(409, "REPORT_TRANSITION_CONFLICT", "The report is not waiting for information")
        report.status = "UNDER_REVIEW"
        report.updated_at = datetime.now(timezone.utc)
        self.repo.add_history(ReportStatusHistory(
            report_id=report.id,
            old_status="NEEDS_INFORMATION",
            new_status="UNDER_REVIEW",
            changed_by=user.id,
            remark=f"Citizen reply: {reply.strip()}",
            changed_at=datetime.now(timezone.utc),
        ))
        self.session.commit()
        self.session.refresh(report)
        return report

    def reopen(self, report_id: int, user) -> CivicReport:
        report = self.get_owned_or_visible(report_id, user)
        if report.status != "RESOLVED":
            raise ReportError(409, "REPORT_TRANSITION_CONFLICT", "Only resolved reports can be reopened")
        resolved_at = report.resolved_at
        if resolved_at:
            if resolved_at.tzinfo is None:
                resolved_at = resolved_at.replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) - resolved_at > timedelta(days=7):
                raise ReportError(409, "REPORT_REOPEN_EXPIRED", "The 7-day reopen period has expired")
        report.status = "REOPENED"
        report.updated_at = datetime.now(timezone.utc)
        self.repo.add_history(ReportStatusHistory(
            report_id=report.id,
            old_status="RESOLVED",
            new_status="REOPENED",
            changed_by=user.id,
            remark="Citizen reopened the resolved report",
            changed_at=datetime.now(timezone.utc),
        ))
        self.session.commit()
        self.session.refresh(report)
        return report

    def feedback(self, report_id: int, user, rating: int, comment: str | None) -> ReportFeedback:
        report = self.get_owned_or_visible(report_id, user)
        if report.status not in {"RESOLVED", "CLOSED"}:
            raise ReportError(409, "REPORT_FEEDBACK_UNAVAILABLE", "Feedback is available after resolution")
        existing = self.session.query(ReportFeedback).filter(
            ReportFeedback.report_id == report_id,
            ReportFeedback.citizen_id == user.id,
        ).first()
        if existing:
            raise ReportError(409, "REPORT_FEEDBACK_EXISTS", "Feedback has already been submitted")
        feedback = ReportFeedback(
            report_id=report_id,
            citizen_id=user.id,
            rating=rating,
            comment=comment.strip() if comment else None,
            created_at=datetime.now(timezone.utc),
        )
        self.session.add(feedback)
        self.session.commit()
        self.session.refresh(feedback)
        return feedback

    def upload_photo(self, report_id: int, user, upload) -> ReportAttachment:
        report = self.get_owned_or_visible(report_id, user)
        allowed = {"image/jpeg", "image/png"}
        if upload.content_type not in allowed:
            raise ReportError(415, "ATTACHMENT_INVALID_TYPE", "Only JPG and PNG images are allowed")
        data = upload.file.read()
        if len(data) > 5 * 1024 * 1024:
            raise ReportError(413, "ATTACHMENT_TOO_LARGE", "Each photo must be 5 MB or less")
        if len(self.repo.attachments(report_id)) >= 3:
            raise ReportError(409, "ATTACHMENT_LIMIT", "A report can have at most 3 photos")
        try:
            import io
            image = Image.open(io.BytesIO(data))
            image.verify()
            image = Image.open(io.BytesIO(data))
            image_format = image.format
            if image_format not in {"JPEG", "PNG"}:
                raise ReportError(415, "ATTACHMENT_INVALID_TYPE", "Only JPG and PNG images are allowed")
        except ReportError:
            raise
        except Exception:
            raise ReportError(400, "ATTACHMENT_INVALID_IMAGE", "The uploaded file is not a valid image")

        upload_dir = Path(__file__).resolve().parents[2] / "uploads"
        upload_dir.mkdir(parents=True, exist_ok=True)
        extension = ".jpg" if image_format == "JPEG" else ".png"
        filename = f"{uuid4().hex}{extension}"
        target = upload_dir / filename
        image = Image.open(io.BytesIO(data))
        if "exif" in image.info:
            image.info.pop("exif", None)
        image.save(target, format=image_format)

        attachment = ReportAttachment(
            report_id=report_id,
            uploaded_by=user.id,
            file_path=str(target.relative_to(Path(__file__).resolve().parents[2])),
            mime_type=upload.content_type,
            size_bytes=len(data),
            kind="BEFORE",
            created_at=datetime.now(timezone.utc),
        )
        return self.repo.add_attachment(attachment)
