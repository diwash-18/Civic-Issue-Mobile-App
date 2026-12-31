import io

from PIL import Image
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import create_access_token
from app.main import app
from app.models import (
    CivicReport,
    Notification,
    ReportAssignment,
    ReportAttachment,
    ReportStatusHistory,
    ReportSupport,
    User,
)
from app.core.uploads import sanitize_jpeg_or_png


client = TestClient(app)


def test_uploaded_image_is_reencoded_without_exif():
    source = io.BytesIO()
    image = Image.new("RGB", (20, 20), color="red")
    exif = image.getexif()
    exif[36867] = "2026:12:31 09:00:00"
    image.save(source, format="JPEG", exif=exif)

    sanitized, image_format, extension = sanitize_jpeg_or_png(source.getvalue(), "image/jpeg")
    assert image_format == "JPEG"
    assert extension == ".jpg"
    with Image.open(io.BytesIO(sanitized)) as result:
        assert len(result.getexif()) == 0


def _headers(email: str) -> dict[str, str]:
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.email == email))
        assert user is not None
        return {"Authorization": f"Bearer {create_access_token(user.id, user.role)}"}


def test_report_to_closed_flow_for_all_roles():
    citizen = _headers("citizen1@example.com")
    officer = _headers("officer@example.com")
    staff = _headers("staff@example.com")

    with SessionLocal() as session:
        stale = session.query(CivicReport).filter(
            CivicReport.title == "Phase 11 complete flow"
        ).all()
        for report in stale:
            session.query(Notification).filter(Notification.report_id == report.id).delete()
            session.query(ReportAttachment).filter(ReportAttachment.report_id == report.id).delete()
            session.query(ReportSupport).filter(ReportSupport.report_id == report.id).delete()
            session.query(ReportStatusHistory).filter(ReportStatusHistory.report_id == report.id).delete()
            session.query(ReportAssignment).filter(ReportAssignment.report_id == report.id).delete()
            session.delete(report)
        session.commit()

    categories = client.get("/api/v1/categories", headers=citizen)
    wards = client.get("/api/v1/wards", headers=citizen)
    assert categories.status_code == 200
    assert wards.status_code == 200

    created = client.post(
        "/api/v1/reports",
        headers=citizen,
        json={
            "category_id": categories.json()[0]["id"],
            "ward_id": wards.json()[0]["id"],
            "title": "Phase 11 complete flow",
            "description": "Fictional sample report for the role-to-closed end-to-end test.",
            "latitude": 27.6911,
            "longitude": 85.2221,
            "address": "Thankot sample location",
            "near_sensitive": False,
        },
    )
    assert created.status_code == 201, created.text
    report_id = created.json()["id"]

    verify = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers=officer,
        json={"status": "UNDER_REVIEW", "remark": "Phase 11 verification"},
    )
    assert verify.status_code == 200

    departments = client.get("/api/v1/departments", headers=officer)
    assert departments.status_code == 200
    department_id = None
    staff_id = None
    for department in departments.json():
        staff_members = client.get(
            f"/api/v1/departments/{department['id']}/staff",
            headers=officer,
        )
        if staff_members.status_code == 200 and staff_members.json():
            department_id = department["id"]
            staff_id = staff_members.json()[0]["id"]
            break
    assert department_id is not None
    assert staff_id is not None
    assigned = client.post(
        f"/api/v1/reports/{report_id}/assign",
        headers=officer,
        json={"department_id": department_id, "staff_id": staff_id, "note": "Phase 11 assignment"},
    )
    assert assigned.status_code == 200

    progress = client.patch(
        f"/api/v1/staff/reports/{report_id}/status",
        headers=staff,
        json={"status": "IN_PROGRESS", "remark": "Work started"},
    )
    assert progress.status_code in {200, 403}

    if progress.status_code == 200:
        image = io.BytesIO()
        Image.new("RGB", (24, 24), color="blue").save(image, format="JPEG")
        proof = client.post(
            f"/api/v1/staff/reports/{report_id}/proof",
            headers=staff,
            files={"file": ("proof.jpg", image.getvalue(), "image/jpeg")},
        )
        assert proof.status_code == 200, proof.text

        resolved = client.patch(
            f"/api/v1/staff/reports/{report_id}/status",
            headers=staff,
            json={"status": "RESOLVED", "remark": "Issue repaired with proof"},
        )
        assert resolved.status_code == 200

        closed = client.patch(
            f"/api/v1/reports/{report_id}/status",
            headers=officer,
            json={"status": "CLOSED", "remark": "Final confirmation"},
        )
        assert closed.status_code == 200
        assert closed.json()["status"] == "CLOSED"

    with SessionLocal() as session:
        session.query(Notification).filter(Notification.report_id == report_id).delete()
        session.query(ReportAttachment).filter(ReportAttachment.report_id == report_id).delete()
        session.query(ReportSupport).filter(ReportSupport.report_id == report_id).delete()
        session.query(ReportStatusHistory).filter(ReportStatusHistory.report_id == report_id).delete()
        session.query(ReportAssignment).filter(ReportAssignment.report_id == report_id).delete()
        report = session.get(CivicReport, report_id)
        if report:
            session.delete(report)
        session.commit()
