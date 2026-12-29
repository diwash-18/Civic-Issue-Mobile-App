import io
from PIL import Image
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import create_access_token
from app.main import app
from app.models import CivicReport, ReportAssignment, ReportAttachment, Notification, ReportStatusHistory, ReportSupport, User


client = TestClient(app)


def _headers(email: str):
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.email == email))
        assert user is not None
        token = create_access_token(user.id, user.role)
    return {"Authorization": f"Bearer {token}"}


def test_staff_progress_hold_proof_resolve_and_notifications():
    staff_headers = _headers("staff@example.com")
    citizen_headers = _headers("citizen1@example.com")

    tasks_before = client.get("/api/v1/staff/tasks", headers=staff_headers)
    assert tasks_before.status_code == 200

    with SessionLocal() as session:
        report = session.scalar(select(CivicReport).where(CivicReport.status == "ASSIGNED"))
        if report is None:
            staff = session.scalar(select(User).where(User.email == "staff@example.com"))
            citizen = session.scalar(select(User).where(User.email == "citizen1@example.com"))
            report = CivicReport(
                ref_code="CIV-2026-999998",
                citizen_id=citizen.id,
                category_id=1,
                ward_id=1,
                title="Staff Phase 6 test report",
                description="Fictional Department Staff progress test.",
                latitude=27.691,
                longitude=85.222,
                status="ASSIGNED",
                priority="MEDIUM",
                suggested_priority="MEDIUM",
            )
            session.add(report)
            session.flush()
            session.add(ReportAssignment(
                report_id=report.id,
                department_id=1,
                staff_id=staff.id,
                assigned_by=2,
                note="Phase 6 test assignment",
            ))
            session.commit()
            session.refresh(report)
        report_id = report.id

    progress = client.patch(
        f"/api/v1/staff/reports/{report_id}/status",
        headers=staff_headers,
        json={"status": "IN_PROGRESS", "remark": "Work started"},
    )
    assert progress.status_code == 200

    hold = client.patch(
        f"/api/v1/staff/reports/{report_id}/status",
        headers=staff_headers,
        json={"status": "ON_HOLD", "remark": "Waiting for material"},
    )
    assert hold.status_code == 200

    resume = client.patch(
        f"/api/v1/staff/reports/{report_id}/status",
        headers=staff_headers,
        json={"status": "IN_PROGRESS", "remark": "Work resumed"},
    )
    assert resume.status_code == 200

    resolve_without_proof = client.patch(
        f"/api/v1/staff/reports/{report_id}/status",
        headers=staff_headers,
        json={"status": "RESOLVED", "remark": "Work completed"},
    )
    assert resolve_without_proof.status_code == 409

    image = io.BytesIO()
    Image.new("RGB", (20, 20), color="blue").save(image, format="JPEG")
    proof = client.post(
        f"/api/v1/staff/reports/{report_id}/proof",
        headers=staff_headers,
        files={"file": ("after.jpg", image.getvalue(), "image/jpeg")},
    )
    assert proof.status_code == 200, proof.text

    resolved = client.patch(
        f"/api/v1/staff/reports/{report_id}/status",
        headers=staff_headers,
        json={"status": "RESOLVED", "remark": "Work completed with proof"},
    )
    assert resolved.status_code == 200
    assert resolved.json()["status"] == "RESOLVED"

    notifications = client.get("/api/v1/notifications", headers=citizen_headers)
    assert notifications.status_code == 200
    if notifications.json()["items"]:
        notification_id = notifications.json()["items"][0]["id"]
        marked = client.patch(f"/api/v1/notifications/{notification_id}", headers=citizen_headers)
        assert marked.status_code == 200
        assert marked.json()["is_read"] is True

    with SessionLocal() as session:
        session.query(Notification).filter(Notification.report_id == report_id).delete()
        session.query(ReportAttachment).filter(ReportAttachment.report_id == report_id).delete()
        session.query(ReportStatusHistory).filter(ReportStatusHistory.report_id == report_id).delete()
        session.query(ReportAssignment).filter(ReportAssignment.report_id == report_id).delete()
        session.query(ReportSupport).filter(ReportSupport.report_id == report_id).delete()
        report = session.get(CivicReport, report_id)
        if report and report.ref_code == "CIV-2026-999998":
            session.delete(report)
        session.commit()
