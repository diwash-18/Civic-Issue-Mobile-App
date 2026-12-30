from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    CivicReport,
    Department,
    IssueCategory,
    Notification,
    ReportAssignment,
    ReportAttachment,
    ReportDuplicate,
    ReportStatusHistory,
    ReportSupport,
    User,
    Ward,
)
from app.repositories.base import BaseRepository


class ReportRepository(BaseRepository[CivicReport]):
    def __init__(self, session: Session):
        super().__init__(session)

    def get_ward(self, ward_id: int) -> Ward | None:
        return self._session.get(Ward, ward_id)

    def get_category(self, category_id: int) -> IssueCategory | None:
        return self._session.get(IssueCategory, category_id)

    def list_wards(self) -> list[Ward]:
        return list(self._session.scalars(
            select(Ward).where(Ward.municipality == "Chandragiri Municipality").order_by(Ward.ward_no)
        ))

    def list_categories(self) -> list[IssueCategory]:
        return list(self._session.scalars(
            select(IssueCategory).where(IssueCategory.is_active == True).order_by(IssueCategory.id)
        ))

    def get_report(self, report_id: int) -> CivicReport | None:
        return self._session.get(CivicReport, report_id)

    def get_report_by_ref(self, ref_code: str) -> CivicReport | None:
        return self._session.scalar(select(CivicReport).where(CivicReport.ref_code == ref_code))

    def add(self, report: CivicReport) -> CivicReport:
        self._session.add(report)
        self._session.flush()
        return report

    def list_reports(self, *, citizen_id: int | None, ward_id: int | None, category_id: int | None,
                     status: str | None, search: str | None, page: int, page_size: int) -> tuple[list[CivicReport], int]:
        query = select(CivicReport)
        count_query = select(func.count()).select_from(CivicReport)
        if citizen_id is not None:
            query = query.where(CivicReport.citizen_id == citizen_id)
            count_query = count_query.where(CivicReport.citizen_id == citizen_id)
        if ward_id is not None:
            query = query.where(CivicReport.ward_id == ward_id)
            count_query = count_query.where(CivicReport.ward_id == ward_id)
        if category_id is not None:
            query = query.where(CivicReport.category_id == category_id)
            count_query = count_query.where(CivicReport.category_id == category_id)
        if status:
            query = query.where(CivicReport.status == status)
            count_query = count_query.where(CivicReport.status == status)
        if search:
            term = f"%{search.strip()}%"
            query = query.where(CivicReport.title.ilike(term) | CivicReport.description.ilike(term) | CivicReport.ref_code.ilike(term))
            count_query = count_query.where(CivicReport.title.ilike(term) | CivicReport.description.ilike(term) | CivicReport.ref_code.ilike(term))
        total = self._session.scalar(count_query) or 0
        items = list(self._session.scalars(query.order_by(CivicReport.created_at.desc()).offset((page - 1) * page_size).limit(page_size)))
        return items, total

    def count_today(self, citizen_id: int, start: datetime) -> int:
        return self._session.scalar(
            select(func.count()).select_from(CivicReport).where(
                CivicReport.citizen_id == citizen_id,
                CivicReport.created_at >= start,
            )
        ) or 0

    def add_history(self, history: ReportStatusHistory) -> None:
        self._session.add(history)

    def add_attachment(self, attachment: ReportAttachment) -> ReportAttachment:
        self._session.add(attachment)
        self._session.flush()
        return attachment

    def get_support(self, report_id: int, user_id: int) -> ReportSupport | None:
        return self._session.get(ReportSupport, (report_id, user_id))

    def add_support(self, support: ReportSupport) -> None:
        self._session.add(support)
        self._session.flush()

    def remove_support(self, support: ReportSupport) -> None:
        self._session.delete(support)
        self._session.flush()

    def count_supports(self, report_id: int) -> int:
        return self._session.scalar(select(func.count()).select_from(ReportSupport).where(ReportSupport.report_id == report_id)) or 0

    def attachments(self, report_id: int) -> list[ReportAttachment]:
        return list(self._session.scalars(select(ReportAttachment).where(ReportAttachment.report_id == report_id).order_by(ReportAttachment.created_at.desc())))

    def history(self, report_id: int) -> list[ReportStatusHistory]:
        return list(self._session.scalars(select(ReportStatusHistory).where(ReportStatusHistory.report_id == report_id).order_by(ReportStatusHistory.changed_at.desc())))

    def list_departments(self) -> list[Department]:
        return list(self._session.scalars(
            select(Department).where(Department.is_active == True).order_by(Department.name)
        ))

    def get_department(self, department_id: int) -> Department | None:
        return self._session.get(Department, department_id)

    def list_staff(self, department_id: int | None = None) -> list[User]:
        query = select(User).where(User.role == "STAFF", User.is_active == True)
        if department_id is not None:
            query = query.where(User.department_id == department_id)
        return list(self._session.scalars(query.order_by(User.full_name)))

    def list_staff_tasks(self, staff_id: int) -> list[CivicReport]:
        assigned_ids = select(ReportAssignment.report_id).where(
            ReportAssignment.staff_id == staff_id,
            ReportAssignment.ended_at == None,
        )
        return list(self._session.scalars(
            select(CivicReport).where(CivicReport.id.in_(assigned_ids)).order_by(CivicReport.updated_at.desc())
        ))

    def staff_assignment(self, report_id: int, staff_id: int) -> ReportAssignment | None:
        return self._session.scalar(select(ReportAssignment).where(
            ReportAssignment.report_id == report_id,
            ReportAssignment.staff_id == staff_id,
            ReportAssignment.ended_at == None,
        ).order_by(ReportAssignment.assigned_at.desc()))

    def list_notifications(self, user_id: int, page: int, page_size: int) -> tuple[list[Notification], int, int]:
        base = select(Notification).where(Notification.user_id == user_id)
        total = self._session.scalar(select(func.count()).select_from(Notification).where(Notification.user_id == user_id)) or 0
        unread = self._session.scalar(select(func.count()).select_from(Notification).where(
            Notification.user_id == user_id,
            Notification.is_read == False,
        )) or 0
        items = list(self._session.scalars(
            base.order_by(Notification.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        ))
        return items, total, unread

    def get_notification(self, notification_id: int, user_id: int) -> Notification | None:
        return self._session.scalar(select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == user_id,
        ))

    def mark_notification_read(self, notification: Notification) -> Notification:
        notification.is_read = True
        self._session.flush()
        return notification

    def count_after_proof(self, report_id: int) -> int:
        return self._session.scalar(select(func.count()).select_from(ReportAttachment).where(
            ReportAttachment.report_id == report_id,
            ReportAttachment.kind == "AFTER",
        )) or 0

    def get_active_staff(self, staff_id: int, department_id: int) -> User | None:
        return self._session.scalar(select(User).where(
            User.id == staff_id,
            User.role == "STAFF",
            User.is_active == True,
            User.department_id == department_id,
        ))

    def add_assignment(self, assignment: ReportAssignment) -> ReportAssignment:
        self._session.add(assignment)
        self._session.flush()
        return assignment

    def add_notification(self, notification: Notification) -> None:
        self._session.add(notification)

    def all_valid_reports(self) -> list[CivicReport]:
        open_statuses = ("REJECTED",)
        return list(self._session.scalars(
            select(CivicReport).where(CivicReport.status.notin_(open_statuses))
        ))

    def duplicate_candidates(self, category_id: int, since: datetime) -> list[CivicReport]:
        open_statuses = ("SUBMITTED", "UNDER_REVIEW", "NEEDS_INFORMATION", "ASSIGNED", "IN_PROGRESS", "ON_HOLD", "REOPENED")
        return list(self._session.scalars(
            select(CivicReport).where(
                CivicReport.category_id == category_id,
                CivicReport.status.in_(open_statuses),
                CivicReport.created_at >= since,
            ).order_by(CivicReport.created_at.desc())
        ))

    def get_duplicate(self, report_id: int, matched_id: int) -> ReportDuplicate | None:
        return self._session.scalar(select(ReportDuplicate).where(
            ReportDuplicate.report_id == report_id,
            ReportDuplicate.matched_id == matched_id,
        ))

    def list_duplicates(self, report_id: int) -> list[ReportDuplicate]:
        return list(self._session.scalars(
            select(ReportDuplicate).where(
                (ReportDuplicate.report_id == report_id) | (ReportDuplicate.matched_id == report_id)
            ).order_by(ReportDuplicate.id.desc())
        ))

    def add_duplicate(self, duplicate: ReportDuplicate) -> ReportDuplicate:
        self._session.add(duplicate)
        self._session.flush()
        return duplicate
