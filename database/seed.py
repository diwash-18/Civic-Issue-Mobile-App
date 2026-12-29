import json
import os
import sys
from datetime import datetime
from pathlib import Path

from passlib.hash import argon2
from sqlalchemy import select
from sqlalchemy.orm import Session

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import settings
from app.core.database import engine
from app.models import (
    AuditLog,
    CivicReport,
    Department,
    IssueCategory,
    Notification,
    ReportAssignment,
    ReportDuplicate,
    ReportStatusHistory,
    ReportSupport,
    User,
    Ward,
)


DATA = ROOT / "database" / "mock_data"


def load(name: str) -> list[dict]:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def parse_datetime(value: str | None):
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def main() -> None:
    if settings.app_env.lower() == "production":
        raise RuntimeError("Refusing to seed mock data in production.")
    if not settings.demo_password:
        raise RuntimeError("DEMO_PASSWORD must be set in backend/.env.")

    password_hash = argon2.hash(settings.demo_password)
    with Session(engine) as session:
        ward_by_no = {}
        for item in load("wards.json"):
            ward = session.scalar(
                select(Ward).where(Ward.municipality == item["municipality"], Ward.ward_no == item["ward_no"])
            )
            if ward is None:
                ward = Ward(municipality=item["municipality"], ward_no=item["ward_no"], name=item["name"])
                session.add(ward)
                session.flush()
            ward_by_no[item["ward_no"]] = ward

        department_by_name = {}
        for item in load("departments.json"):
            department = session.scalar(select(Department).where(Department.name == item["name"]))
            if department is None:
                department = Department(name=item["name"], contact=item["contact"], is_active=item["is_active"])
                session.add(department)
                session.flush()
            department_by_name[item["name"]] = department

        category_by_name = {}
        for item in load("categories.json"):
            category = session.scalar(select(IssueCategory).where(IssueCategory.name == item["name"]))
            if category is None:
                category = IssueCategory(
                    name=item["name"],
                    severity=item["severity"],
                    department_id=department_by_name[item["department"]].id,
                    sla_hours=item["sla_hours"],
                    is_active=item["is_active"],
                )
                session.add(category)
                session.flush()
            category_by_name[item["name"]] = category

        user_by_email = {}
        for item in load("users.json"):
            user = session.scalar(select(User).where(User.email == item["email"]))
            if user is None:
                ward = ward_by_no.get(next((w["ward_no"] for w in load("wards.json") if w["name"] == item["ward"]), None)) if item["ward"] else None
                department = department_by_name.get(item["department"]) if item["department"] else None
                user = User(
                    full_name=item["full_name"],
                    email=item["email"],
                    phone=item["phone"],
                    password_hash=password_hash,
                    role=item["role"],
                    ward_id=ward.id if ward else None,
                    department_id=department.id if department else None,
                    is_active=True,
                )
                session.add(user)
                session.flush()
            user_by_email[item["email"]] = user

        report_by_ref = {}
        for item in load("reports.json"):
            report = session.scalar(select(CivicReport).where(CivicReport.ref_code == item["ref_code"]))
            if report is None:
                report = CivicReport(
                    ref_code=item["ref_code"],
                    citizen_id=user_by_email[item["citizen_email"]].id,
                    category_id=category_by_name[item["category"]].id,
                    ward_id=ward_by_no[item["ward_no"]].id,
                    title=item["title"],
                    description=item["description"],
                    latitude=item["latitude"],
                    longitude=item["longitude"],
                    address=item["address"],
                    status=item["status"],
                    priority=item["priority"],
                    suggested_priority=item["suggested_priority"],
                    near_sensitive=item["near_sensitive"],
                    created_at=parse_datetime(item["created_at"]),
                    updated_at=parse_datetime(item["updated_at"]),
                    resolved_at=parse_datetime(item["resolved_at"]),
                )
                session.add(report)
                session.flush()
            report_by_ref[item["ref_code"]] = report

        for item in load("assignments.json"):
            report = report_by_ref[item["ref_code"]]
            exists = session.scalar(select(ReportAssignment).where(ReportAssignment.report_id == report.id))
            if exists is None:
                session.add(ReportAssignment(
                    report_id=report.id,
                    department_id=department_by_name[item["department"]].id,
                    staff_id=user_by_email[item["staff_email"]].id,
                    assigned_by=user_by_email[item["assigned_by"]].id,
                    note=item["note"],
                    assigned_at=parse_datetime(item["assigned_at"]),
                ))

        for item in load("history.json"):
            report = report_by_ref[item["ref_code"]]
            exists = session.scalar(select(ReportStatusHistory).where(
                ReportStatusHistory.report_id == report.id,
                ReportStatusHistory.new_status == item["new_status"],
            ))
            if exists is None:
                session.add(ReportStatusHistory(
                    report_id=report.id,
                    old_status=item["old_status"],
                    new_status=item["new_status"],
                    changed_by=user_by_email[item["changed_by"]].id,
                    remark=item["remark"],
                    changed_at=parse_datetime(item["changed_at"]),
                ))

        for item in load("supports.json"):
            report = report_by_ref[item["ref_code"]]
            exists = session.get(ReportSupport, (report.id, user_by_email[item["user_email"]].id))
            if exists is None:
                session.add(ReportSupport(report_id=report.id, user_id=user_by_email[item["user_email"]].id))

        for item in load("duplicates.json"):
            report = report_by_ref[item["report_ref"]]
            matched = report_by_ref[item["matched_ref"]]
            exists = session.scalar(select(ReportDuplicate).where(
                ReportDuplicate.report_id == report.id,
                ReportDuplicate.matched_id == matched.id,
            ))
            if exists is None:
                session.add(ReportDuplicate(
                    report_id=report.id,
                    matched_id=matched.id,
                    similarity=item["similarity"],
                    distance_m=item["distance_m"],
                    decision=item["decision"],
                ))

        for item in load("notifications.json"):
            report = report_by_ref[item["ref_code"]]
            exists = session.scalar(select(Notification).where(
                Notification.user_id == user_by_email[item["user_email"]].id,
                Notification.report_id == report.id,
                Notification.message == item["message"],
            ))
            if exists is None:
                session.add(Notification(
                    user_id=user_by_email[item["user_email"]].id,
                    report_id=report.id,
                    message=item["message"],
                    is_read=item["is_read"],
                ))

        session.commit()

    counts = verify_counts()
    print(json.dumps(counts, indent=2))


def verify_counts() -> dict[str, int]:
    from app.models import (
        CivicReport, Department, IssueCategory, Notification, ReportAssignment,
        ReportDuplicate, ReportStatusHistory, ReportSupport, User, Ward,
    )

    with Session(engine) as session:
        return {
            "wards": session.query(Ward).count(),
            "departments": session.query(Department).count(),
            "categories": session.query(IssueCategory).count(),
            "users": session.query(User).count(),
            "reports": session.query(CivicReport).count(),
            "assignments": session.query(ReportAssignment).count(),
            "history": session.query(ReportStatusHistory).count(),
            "supports": session.query(ReportSupport).count(),
            "duplicates": session.query(ReportDuplicate).count(),
            "notifications": session.query(Notification).count(),
        }


if __name__ == "__main__":
    main()
