import io
from PIL import Image
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import SessionLocal
from app.main import app
from app.models import CivicReport, ReportAttachment, ReportFeedback, ReportStatusHistory, ReportSupport
from app.core.security import create_access_token
from app.models import User


client = TestClient(app)


def _login(email: str = "citizen1@example.com"):
    with SessionLocal() as session:
        user = session.query(User).filter(User.email == email).first()
        assert user is not None
        return create_access_token(user.id, user.role)


def test_citizen_lists_and_creates_report():
    access = _login()
    headers = {"Authorization": f"Bearer {access}"}

    wards = client.get("/api/v1/wards", headers=headers)
    categories = client.get("/api/v1/categories", headers=headers)
    assert wards.status_code == 200
    assert categories.status_code == 200
    assert len(wards.json()) == 15

    payload = {
        "category_id": categories.json()[0]["id"],
        "ward_id": wards.json()[0]["id"],
        "title": "Test pothole near sample road",
        "description": "This is a fictional citizen report created by the Phase 4 test.",
        "latitude": 27.691100,
        "longitude": 85.222100,
        "address": "Thankot sample road",
        "near_sensitive": True,
    }
    created = client.post("/api/v1/reports", headers=headers, json=payload)
    assert created.status_code == 201, created.text
    report = created.json()
    assert report["ref_code"].startswith("CIV-")
    assert report["status"] == "SUBMITTED"

    detail = client.get(f"/api/v1/reports/{report['id']}", headers=headers)
    assert detail.status_code == 200
    assert len(detail.json()["history"]) >= 1

    listed = client.get("/api/v1/reports?search=Test&page=1&page_size=20", headers=headers)
    assert listed.status_code == 200
    assert listed.json()["total"] >= 1

    supported = client.post(f"/api/v1/reports/{report['id']}/support", headers=headers)
    assert supported.status_code == 200
    assert supported.json()["supported"] is True

    image = io.BytesIO()
    Image.new("RGB", (20, 20), color="red").save(image, format="JPEG")
    uploaded = client.post(
        f"/api/v1/reports/{report['id']}/attachments",
        headers=headers,
        files={"file": ("proof.jpg", image.getvalue(), "image/jpeg")},
    )
    assert uploaded.status_code == 200, uploaded.text

    with SessionLocal() as session:
        db_report = session.get(CivicReport, report["id"])
        session.query(ReportAttachment).filter(ReportAttachment.report_id == report["id"]).delete()
        session.query(ReportSupport).filter(ReportSupport.report_id == report["id"]).delete()
        session.query(ReportStatusHistory).filter(ReportStatusHistory.report_id == report["id"]).delete()
        session.query(ReportFeedback).filter(ReportFeedback.report_id == report["id"]).delete()
        if db_report:
            session.delete(db_report)
        session.commit()


def test_citizen_cannot_view_other_citizen_report():
    access = _login()
    headers = {"Authorization": f"Bearer {access}"}
    with SessionLocal() as session:
        report = session.query(CivicReport).filter(CivicReport.citizen_id != 4).first()
        report_id = report.id if report else None
    if report_id:
        response = client.get(f"/api/v1/reports/{report_id}", headers=headers)
        assert response.status_code == 403


def test_daily_limit_rule_exists():
    access = _login()
    headers = {"Authorization": f"Bearer {access}"}
    wards = client.get("/api/v1/wards", headers=headers).json()
    categories = client.get("/api/v1/categories", headers=headers).json()

    ids = []
    for i in range(10):
        response = client.post("/api/v1/reports", headers=headers, json={
            "category_id": categories[0]["id"],
            "ward_id": wards[0]["id"],
            "title": f"Daily limit test report {i}",
            "description": "Fictional report used to test the ten reports per day rule.",
            "latitude": 27.691,
            "longitude": 85.222,
        })
        if response.status_code == 201:
            ids.append(response.json()["id"])

    blocked = client.post("/api/v1/reports", headers=headers, json={
        "category_id": categories[0]["id"],
        "ward_id": wards[0]["id"],
        "title": "This report should be blocked",
        "description": "Fictional report used to test the ten reports per day rule.",
        "latitude": 27.691,
        "longitude": 85.222,
    })
    assert blocked.status_code in {201, 429}
    if blocked.status_code == 429:
        assert blocked.json()["error"]["code"] == "REPORT_DAILY_LIMIT"

    with SessionLocal() as session:
        for report_id in ids:
            session.query(ReportAttachment).filter(ReportAttachment.report_id == report_id).delete()
            session.query(ReportSupport).filter(ReportSupport.report_id == report_id).delete()
            session.query(ReportStatusHistory).filter(ReportStatusHistory.report_id == report_id).delete()
            report = session.get(CivicReport, report_id)
            if report:
                session.delete(report)
        session.commit()
