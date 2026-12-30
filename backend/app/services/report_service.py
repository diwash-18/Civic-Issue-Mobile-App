from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from PIL import Image
from sqlalchemy.orm import Session

from app.models import (
    CivicReport,
    IssueCategory,
    Notification,
    ReportAssignment,
    ReportAttachment,
    ReportFeedback,
    ReportDuplicate,
    ReportStatusHistory,
    ReportSupport,
)
from app.analytics.duplicate import DuplicateDetector
from app.analytics.priority import ForestPriority, PriorityStrategy, RulePriority
from app.repositories.report_repository import ReportRepository


class ReportError(Exception):
    def __init__(self, status_code: int, code: str, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message


class PriorityInput:
    def __init__(
        self,
        severity: int,
        supporter_count: int,
        near_sensitive: bool,
        category_id: int = 0,
        ward_id: int = 0,
        reopen_count: int = 0,
        title: str = "",
        description: str = "",
    ):
        self.severity = severity
        self.supporter_count = supporter_count
        self.near_sensitive = near_sensitive
        self.category_id = category_id
        self.ward_id = ward_id
        self.reopen_count = reopen_count
        text = f"{title} {description}".lower()
        self.keyword_flags = {
            "danger": "danger" in text,
            "accident": "accident" in text,
            "flood": "flood" in text,
        }
        created = datetime.now(timezone.utc)
        self.hour = created.hour
        self.month = created.month


class ReportService:
    def __init__(
        self,
        session: Session,
        duplicate_detector: DuplicateDetector | None = None,
        priority_strategy: PriorityStrategy | None = None,
    ):
        self.session = session
        self.repo = ReportRepository(session)
        self.duplicate_detector = duplicate_detector or DuplicateDetector()
        self.priority_strategy = priority_strategy or ForestPriority(RulePriority())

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
        suggested_priority = self.priority_strategy.predict(PriorityInput(
            severity=category.severity,
            supporter_count=0,
            near_sensitive=data.near_sensitive,
            category_id=category.id,
            ward_id=ward.id,
            reopen_count=0,
            title=data.title,
            description=data.description,
        ))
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
        if user.role == "OFFICER" and user.ward_id is not None and report.ward_id != user.ward_id:
            raise ReportError(403, "REPORT_WARD_FORBIDDEN", "This report is outside your ward")
        return report

    def change_status(self, report_id: int, user, new_status: str, remark: str | None) -> CivicReport:
        if user.role != "OFFICER":
            raise ReportError(403, "REPORT_OFFICER_ONLY", "Only officers can change report status")
        report = self.get_owned_or_visible(report_id, user)
        allowed = {
            "SUBMITTED": {"UNDER_REVIEW"},
            "UNDER_REVIEW": {"NEEDS_INFORMATION", "ASSIGNED", "REJECTED"},
            "NEEDS_INFORMATION": {"UNDER_REVIEW", "REJECTED"},
            "ASSIGNED": {"IN_PROGRESS", "ON_HOLD"},
            "IN_PROGRESS": {"ON_HOLD", "RESOLVED"},
            "ON_HOLD": {"IN_PROGRESS"},
            "RESOLVED": {"CLOSED", "REOPENED"},
            "REOPENED": {"UNDER_REVIEW"},
            "REJECTED": set(),
            "CLOSED": set(),
        }
        if new_status not in allowed.get(report.status, set()):
            raise ReportError(409, "REPORT_TRANSITION_CONFLICT", f"{report.status} cannot change to {new_status}")
        if new_status in {"REJECTED", "ON_HOLD"} and not (remark and remark.strip()):
            raise ReportError(422, "REPORT_REASON_REQUIRED", f"{new_status} requires a reason")
        if new_status == "RESOLVED" and not (remark and remark.strip()):
            raise ReportError(422, "REPORT_REMARK_REQUIRED", "RESOLVED requires a remark")

        old_status = report.status
        report.status = new_status
        report.updated_at = datetime.now(timezone.utc)
        if new_status == "RESOLVED":
            report.resolved_at = datetime.now(timezone.utc)
        self.repo.add_history(ReportStatusHistory(
            report_id=report.id,
            old_status=old_status,
            new_status=new_status,
            changed_by=user.id,
            remark=remark.strip() if remark else None,
            changed_at=datetime.now(timezone.utc),
        ))
        self.repo.add_notification(Notification(
            user_id=report.citizen_id,
            report_id=report.id,
            message=f"{report.ref_code} status changed to {new_status}",
            is_read=False,
            created_at=datetime.now(timezone.utc),
        ))
        self.session.commit()
        self.session.refresh(report)
        return report

    def override_priority(self, report_id: int, user, priority: str) -> CivicReport:
        if user.role != "OFFICER":
            raise ReportError(403, "REPORT_OFFICER_ONLY", "Only officers can override priority")
        if priority not in {"LOW", "MEDIUM", "HIGH"}:
            raise ReportError(422, "PRIORITY_INVALID", "Priority must be LOW, MEDIUM or HIGH")
        report = self.get_owned_or_visible(report_id, user)
        report.priority = priority
        report.updated_at = datetime.now(timezone.utc)
        self.session.commit()
        self.session.refresh(report)
        return report

    def assign(self, report_id: int, user, department_id: int, staff_id: int | None, note: str | None) -> CivicReport:
        if user.role != "OFFICER":
            raise ReportError(403, "REPORT_OFFICER_ONLY", "Only officers can assign reports")
        report = self.get_owned_or_visible(report_id, user)
        department = self.repo.get_department(department_id)
        if department is None or not department.is_active:
            raise ReportError(404, "DEPARTMENT_NOT_FOUND", "Department was not found")
        if report.status not in {"UNDER_REVIEW", "NEEDS_INFORMATION", "ASSIGNED"}:
            raise ReportError(409, "REPORT_TRANSITION_CONFLICT", "The report cannot be assigned from this status")
        if staff_id is not None:
            staff = self.repo.get_active_staff(staff_id, department_id)
            if staff is None:
                raise ReportError(422, "STAFF_INVALID", "Staff member is invalid or belongs to another department")
        else:
            staff = None
        now = datetime.now(timezone.utc)
        old_status = report.status
        report.status = "ASSIGNED"
        report.updated_at = now
        self.repo.add_assignment(ReportAssignment(
            report_id=report.id,
            department_id=department.id,
            staff_id=staff.id if staff else None,
            assigned_by=user.id,
            note=note.strip() if note else None,
            assigned_at=now,
        ))
        self.repo.add_history(ReportStatusHistory(
            report_id=report.id,
            old_status=old_status,
            new_status="ASSIGNED",
            changed_by=user.id,
            remark=note.strip() if note else "Report assigned",
            changed_at=now,
        ))
        self.repo.add_notification(Notification(
            user_id=report.citizen_id,
            report_id=report.id,
            message=f"{report.ref_code} was assigned to {department.name}",
            is_read=False,
            created_at=now,
        ))
        self.session.commit()
        self.session.refresh(report)
        return report

    def list_departments(self):
        return self.repo.list_departments()

    def list_staff(self, department_id: int | None):
        return self.repo.list_staff(department_id)

    def list_staff_tasks(self, user) -> list[CivicReport]:
        if user.role != "STAFF":
            raise ReportError(403, "STAFF_ONLY", "Only department staff can view tasks")
        return self.repo.list_staff_tasks(user.id)

    def staff_change_status(self, report_id: int, user, new_status: str, remark: str | None) -> CivicReport:
        if user.role != "STAFF":
            raise ReportError(403, "STAFF_ONLY", "Only department staff can update assigned tasks")
        report = self.repo.get_report(report_id)
        if report is None:
            raise ReportError(404, "REPORT_NOT_FOUND", "Report was not found")
        assignment = self.repo.staff_assignment(report_id, user.id)
        if assignment is None:
            raise ReportError(403, "STAFF_ASSIGNMENT_FORBIDDEN", "This task is not assigned to you")

        allowed = {
            "ASSIGNED": {"IN_PROGRESS", "ON_HOLD"},
            "IN_PROGRESS": {"ON_HOLD", "RESOLVED"},
            "ON_HOLD": {"IN_PROGRESS"},
        }
        if new_status not in allowed.get(report.status, set()):
            raise ReportError(409, "REPORT_TRANSITION_CONFLICT", f"{report.status} cannot change to {new_status}")
        if new_status in {"ON_HOLD", "RESOLVED"} and not (remark and remark.strip()):
            raise ReportError(422, "REPORT_REMARK_REQUIRED", f"{new_status} requires a remark")
        if new_status == "RESOLVED" and self.repo.count_after_proof(report_id) < 1:
            raise ReportError(409, "PROOF_REQUIRED", "Resolve requires at least one AFTER proof photo")

        old_status = report.status
        report.status = new_status
        report.updated_at = datetime.now(timezone.utc)
        if new_status == "RESOLVED":
            report.resolved_at = datetime.now(timezone.utc)
        now = datetime.now(timezone.utc)
        self.repo.add_history(ReportStatusHistory(
            report_id=report.id,
            old_status=old_status,
            new_status=new_status,
            changed_by=user.id,
            remark=remark.strip() if remark else None,
            changed_at=now,
        ))
        self.repo.add_notification(Notification(
            user_id=report.citizen_id,
            report_id=report.id,
            message=f"{report.ref_code} status changed to {new_status}",
            is_read=False,
            created_at=now,
        ))
        self.session.commit()
        self.session.refresh(report)
        return report

    def notifications(self, user, page: int, page_size: int):
        items, total, unread = self.repo.list_notifications(user.id, page, page_size)
        return items, total, unread

    def mark_notification_read(self, notification_id: int, user):
        notification = self.repo.get_notification(notification_id, user.id)
        if notification is None:
            raise ReportError(404, "NOTIFICATION_NOT_FOUND", "Notification was not found")
        notification = self.repo.mark_notification_read(notification)
        self.session.commit()
        self.session.refresh(notification)
        return notification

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

    def check_duplicates(
        self,
        *,
        category_id: int,
        title: str,
        description: str,
        latitude: float,
        longitude: float,
    ):
        category = self.repo.get_category(category_id)
        if category is None or not category.is_active:
            raise ReportError(404, "CATEGORY_NOT_FOUND", "Category was not found")
        since = datetime.now(timezone.utc) - timedelta(days=30)
        reports = self.repo.duplicate_candidates(category_id, since)
        candidates = [(report, f"{report.title} {report.description}") for report in reports]
        return self.duplicate_detector.analyze(
            f"{title} {description}",
            latitude,
            longitude,
            candidates,
        )

    def find_duplicates_for_report(self, report: CivicReport):
        since = datetime.now(timezone.utc) - timedelta(days=30)
        reports = self.repo.duplicate_candidates(report.category_id, since)
        candidates = [
            candidate for candidate in reports
            if candidate.id != report.id
        ]
        return self.duplicate_detector.analyze(
            f"{report.title} {report.description}",
            float(report.latitude),
            float(report.longitude),
            [(candidate, f"{candidate.title} {candidate.description}") for candidate in candidates],
        )

    def decide_duplicate(
        self,
        report_id: int,
        matched_id: int,
        decision: str,
        user,
        candidate_distance_m: float,
        candidate_similarity: float,
    ) -> CivicReport:
        if user.role != "OFFICER":
            raise ReportError(403, "DUPLICATE_OFFICER_ONLY", "Only officers can decide duplicates")
        report = self.get_owned_or_visible(report_id, user)
        matched = self.repo.get_report(matched_id)
        if matched is None:
            raise ReportError(404, "MATCHED_REPORT_NOT_FOUND", "Matched report was not found")
        if decision not in {"CONFIRMED", "DISMISSED"}:
            raise ReportError(422, "DUPLICATE_DECISION_INVALID", "Decision must be CONFIRMED or DISMISSED")

        existing = self.repo.get_duplicate(report_id, matched_id)
        if existing is None:
            existing = ReportDuplicate(
                report_id=report_id,
                matched_id=matched_id,
                similarity=candidate_similarity,
                distance_m=candidate_distance_m,
                decision=decision,
                decided_by=user.id,
            )
            self.repo.add_duplicate(existing)
        else:
            existing.decision = decision
            existing.decided_by = user.id
            existing.similarity = candidate_similarity
            existing.distance_m = candidate_distance_m

        if decision == "CONFIRMED":
            old_status = report.status
            report.status = "CLOSED"
            report.updated_at = datetime.now(timezone.utc)
            remark = f"Confirmed duplicate of {matched.ref_code}"
            now = datetime.now(timezone.utc)
            self.repo.add_history(ReportStatusHistory(
                report_id=report.id,
                old_status=old_status,
                new_status="CLOSED",
                changed_by=user.id,
                remark=remark,
                changed_at=now,
            ))
            self.repo.add_notification(Notification(
                user_id=report.citizen_id,
                report_id=report.id,
                message=f"{report.ref_code} was confirmed as a duplicate of {matched.ref_code}",
                is_read=False,
                created_at=now,
            ))

        self.session.commit()
        self.session.refresh(report)
        return report
