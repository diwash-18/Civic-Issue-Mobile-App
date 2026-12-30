from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import CivicReport, IssueCategory, ReportDuplicate, Ward
from app.repositories.base import BaseRepository


class AnalyticsRepository(BaseRepository[CivicReport]):
    def __init__(self, session: Session):
        super().__init__(session)

    def all_reports(self) -> list[CivicReport]:
        confirmed_ids = select(ReportDuplicate.report_id).where(
            ReportDuplicate.decision == "CONFIRMED"
        )
        return list(self._session.scalars(
            select(CivicReport).where(
                CivicReport.status != "REJECTED",
                CivicReport.id.notin_(confirmed_ids),
            )
        ))

    def count_by_category(self) -> list[tuple[str, int]]:
        rows = self._session.execute(
            select(IssueCategory.name, func.count(CivicReport.id))
            .join(CivicReport, CivicReport.category_id == IssueCategory.id)
            .group_by(IssueCategory.name)
            .order_by(func.count(CivicReport.id).desc())
        ).all()
        return [(str(row[0]), int(row[1])) for row in rows]

    def count_by_ward(self) -> list[tuple[str, int]]:
        rows = self._session.execute(
            select(Ward.name, func.count(CivicReport.id))
            .join(CivicReport, CivicReport.ward_id == Ward.id)
            .group_by(Ward.name)
            .order_by(func.count(CivicReport.id).desc())
        ).all()
        return [(str(row[0]), int(row[1])) for row in rows]

    def count_by_status(self) -> list[tuple[str, int]]:
        rows = self._session.execute(
            select(CivicReport.status, func.count(CivicReport.id))
            .group_by(CivicReport.status)
            .order_by(func.count(CivicReport.id).desc())
        ).all()
        return [(str(row[0]), int(row[1])) for row in rows]

    def monthly_counts(self) -> list[tuple[str, int]]:
        rows = self._session.execute(
            select(
                func.date_format(CivicReport.created_at, "%Y-%m"),
                func.count(CivicReport.id),
            ).group_by(func.date_format(CivicReport.created_at, "%Y-%m"))
            .order_by(func.date_format(CivicReport.created_at, "%Y-%m"))
        ).all()
        return [(str(row[0]), int(row[1])) for row in rows]
