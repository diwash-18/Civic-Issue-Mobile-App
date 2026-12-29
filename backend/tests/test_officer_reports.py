from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import create_access_token
from app.main import app
from app.models import CivicReport, Department, ReportAssignment, ReportStatusHistory, Notification, ReportSupport, User, Ward, IssueCategory


client = TestClient(app)


def _token(email: str):
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.email == email))
        assert user is not None
        return create_access_token(user.id, user.role)


def _headers(email: str):
    return {"Authorization": f"Bearer {_token(email)}"}


def test_officer_status_assignment_priority_and_role_guard():
    citizen_headers = _headers("citizen1@example.com")
    officer_headers = _headers("officer@example.com")

    wards = client.get("/api/v1/wards", headers=citizen_headers)
    categories = client.get("/api/v1/categories", headers=citizen_headers)
    assert wards.status_code == 200

    created = client.post("/api/v1/reports", headers=citizen_headers, json={
        "category_id": categories.json()[0]["id"],
        "ward_id": 1,
        "title": "Officer workflow test report",
        "description": "Fictional report for Phase 5 officer workflow testing.",
        "latitude": 27.6911,
        "longitude": 85.2221,
    })
    assert created.status_code == 201, created.text
    report_id = created.json()["id"]

    citizen_status = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers=citizen_headers,
        json={"status": "UNDER_REVIEW", "remark": "Not allowed"},
    )
    assert citizen_status.status_code == 403

    invalid = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers=officer_headers,
        json={"status": "RESOLVED", "remark": "Skip review"},
    )
    assert invalid.status_code == 409

    verify = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers=officer_headers,
        json={"status": "UNDER_REVIEW", "remark": "Officer verification"},
    )
    assert verify.status_code == 200

    priority = client.patch(
        f"/api/v1/reports/{report_id}/priority",
        headers=officer_headers,
        json={"priority": "HIGH"},
    )
    assert priority.status_code == 200
    assert priority.json()["priority"] == "HIGH"

    departments = client.get("/api/v1/departments", headers=officer_headers)
    assert departments.status_code == 200
    assert len(departments.json()) >= 1

    department_id = departments.json()[0]["id"]
    staff = client.get(f"/api/v1/departments/{department_id}/staff", headers=officer_headers)
    assert staff.status_code == 200

    assignment = client.post(
        f"/api/v1/reports/{report_id}/assign",
        headers=officer_headers,
        json={"department_id": department_id, "staff_id": None, "note": "Phase 5 assignment"},
    )
    assert assignment.status_code == 200
    assert assignment.json()["status"] == "ASSIGNED"

    reject = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers=officer_headers,
        json={"status": "REJECTED", "remark": None},
    )
    assert reject.status_code in {409, 422}

    with SessionLocal() as session:
        session.query(Notification).filter(Notification.report_id == report_id).delete()
        session.query(ReportAssignment).filter(ReportAssignment.report_id == report_id).delete()
        session.query(ReportStatusHistory).filter(ReportStatusHistory.report_id == report_id).delete()
        session.query(ReportSupport).filter(ReportSupport.report_id == report_id).delete()
        report = session.get(CivicReport, report_id)
        if report:
            session.delete(report)
        session.commit()
