from collections import Counter
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.analytics.hotspot import DBSCANHotspot
from app.repositories.analytics_repository import AnalyticsRepository


class AnalyticsService:
    def __init__(self, session: Session, hotspot: DBSCANHotspot | None = None):
        self.repo = AnalyticsRepository(session)
        self.hotspot = hotspot or DBSCANHotspot()

    @staticmethod
    def utc_now() -> datetime:
        return datetime.now(timezone.utc)

    def dashboard(self) -> dict:
        reports = self.repo.all_reports()
        statuses = Counter(report.status for report in reports)
        resolved = [
            report for report in reports
            if report.resolved_at is not None
        ]
        resolution_hours = [
            max(
                0.0,
                (
                    (
                        report.resolved_at.replace(tzinfo=timezone.utc)
                        if report.resolved_at.tzinfo is None
                        else report.resolved_at
                    )
                    - (
                        report.created_at.replace(tzinfo=timezone.utc)
                        if report.created_at.tzinfo is None
                        else report.created_at
                    )
                ).total_seconds() / 3600,
            )
            for report in resolved
        ]
        now = self.utc_now()
        overdue = [
            report for report in reports
            if report.due_at is not None
            and report.status not in {"RESOLVED", "CLOSED", "REJECTED"}
            and (report.due_at.replace(tzinfo=timezone.utc)
                 if report.due_at.tzinfo is None else report.due_at) < now
        ]
        total = len(reports)
        resolved_count = len(resolved)

        monthly = self.repo.monthly_counts()
        latest_counts = [count for _, count in monthly[-3:]]
        forecast = round(sum(latest_counts) / len(latest_counts)) if latest_counts else 0

        return {
            "summary": {
                "total_reports": total,
                "submitted": statuses["SUBMITTED"],
                "in_progress": statuses["IN_PROGRESS"],
                "resolved": statuses["RESOLVED"],
                "closed": statuses["CLOSED"],
                "rejected": statuses["REJECTED"],
                "average_resolution_hours": (
                    round(sum(resolution_hours) / len(resolution_hours), 2)
                    if resolution_hours else None
                ),
                "resolution_rate": round((resolved_count / total * 100) if total else 0.0, 2),
                "overdue_count": len(overdue),
            },
            "by_category": [
                {"label": label, "count": count}
                for label, count in self.repo.count_by_category()
            ],
            "by_ward": [
                {"label": label, "count": count}
                for label, count in self.repo.count_by_ward()
            ],
            "by_status": [
                {"label": label, "count": count}
                for label, count in self.repo.count_by_status()
            ],
            "monthly_trend": [
                {"label": label, "count": count}
                for label, count in monthly
            ],
            "three_month_forecast": forecast,
        }

    def hotspots(self) -> list[dict]:
        reports = self.repo.all_reports()
        clusters = self.hotspot.analyze(reports)
        return [
            {
                "cluster_id": cluster.cluster_id,
                "center_lat": cluster.center_lat,
                "center_lon": cluster.center_lon,
                "report_count": cluster.report_count,
                "top_category_id": cluster.top_category_id,
                "report_ids": list(cluster.report_ids),
            }
            for cluster in clusters
        ]
