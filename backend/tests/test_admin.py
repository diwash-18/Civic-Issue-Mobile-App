import uuid

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import create_access_token
from app.main import app
from app.models import AuditLog, Department, IssueCategory, User, Ward


client = TestClient(app)


def _headers(email: str):
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.email == email))
        assert user is not None
        return {"Authorization": f"Bearer {create_access_token(user.id, user.role)}"}


def test_admin_role_guard_and_master_data_audit():
    admin_headers = _headers("admin@example.com")
    citizen_headers = _headers("citizen1@example.com")

    denied = client.get("/api/v1/admin/users", headers=citizen_headers)
    assert denied.status_code == 403

    users = client.get("/api/v1/admin/users?page=1&page_size=10", headers=admin_headers)
    assert users.status_code == 200
    assert users.json()["total"] >= 27

    email = f"admin-created-{uuid.uuid4().hex}@example.com"
    created = client.post("/api/v1/admin/users", headers=admin_headers, json={
        "full_name": "Phase Seven Officer",
        "email": email,
        "phone": None,
        "password": "StrongPass123!",
        "role": "OFFICER",
        "ward_id": 1,
        "department_id": None,
    })
    assert created.status_code == 200, created.text
    user_id = created.json()["id"]

    deactivated = client.patch(
        f"/api/v1/admin/users/{user_id}",
        headers=admin_headers,
        json={"is_active": False, "full_name": "Phase Seven Officer Updated"},
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["is_active"] is False

    department = client.post("/api/v1/admin/departments", headers=admin_headers, json={
        "name": f"Test Department {uuid.uuid4().hex[:8]}",
        "contact": "test-department@example.com",
    })
    assert department.status_code == 200, department.text
    department_id = department.json()["id"]

    department_update = client.patch(
        f"/api/v1/admin/departments/{department_id}",
        headers=admin_headers,
        json={"contact": "updated@example.com", "is_active": True},
    )
    assert department_update.status_code == 200

    ward = client.post("/api/v1/admin/wards", headers=admin_headers, json={
        "municipality": "Chandragiri Municipality",
        "ward_no": 16,
        "name": "Fictional Test Ward",
    })
    assert ward.status_code == 200, ward.text
    ward_id = ward.json()["id"]

    category = client.post("/api/v1/admin/categories", headers=admin_headers, json={
        "name": f"Test Category {uuid.uuid4().hex[:8]}",
        "severity": 2,
        "department_id": department_id,
        "sla_hours": 48,
    })
    assert category.status_code == 200, category.text
    category_id = category.json()["id"]

    category_update = client.patch(
        f"/api/v1/admin/categories/{category_id}",
        headers=admin_headers,
        json={"severity": 3, "sla_hours": 24},
    )
    assert category_update.status_code == 200

    audit = client.get("/api/v1/admin/audit?page=1&page_size=20", headers=admin_headers)
    assert audit.status_code == 200
    assert audit.json()["total"] >= 4

    with SessionLocal() as session:
        session.query(AuditLog).filter(
            AuditLog.details.in_([
                "Updated user details",
                f"Created {email}",
                "Updated department",
                "Updated ward",
                "Updated category",
            ])
        ).delete(synchronize_session=False)
        session.query(IssueCategory).filter(IssueCategory.id == category_id).delete()
        session.query(Ward).filter(Ward.id == ward_id).delete()
        session.query(Department).filter(Department.id == department_id).delete()
        session.query(User).filter(User.id == user_id).delete()
        session.commit()
