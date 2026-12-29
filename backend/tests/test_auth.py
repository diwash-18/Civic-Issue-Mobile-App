import uuid

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.database import SessionLocal
from app.main import app
from app.models import RefreshToken, User
from app.core.dependencies import require_roles
from fastapi import HTTPException


client = TestClient(app)


def _cleanup(email: str) -> None:
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.email == email))
        if user:
            session.query(RefreshToken).filter(RefreshToken.user_id == user.id).delete()
            session.delete(user)
            session.commit()


def test_register_login_me_refresh_logout():
    email = f"phase2-{uuid.uuid4().hex}@example.com"
    try:
        register = client.post("/api/v1/auth/register", json={
            "full_name": "Phase Two Citizen",
            "email": email,
            "phone": "+977-9890000000",
            "password": "StrongPass123!",
        })
        assert register.status_code == 201, register.text
        tokens = register.json()
        assert tokens["user"]["role"] == "CITIZEN"

        login = client.post("/api/v1/auth/login", json={
            "email": email,
            "password": "StrongPass123!",
        })
        assert login.status_code == 200, login.text
        access = login.json()["access_token"]
        refresh = login.json()["refresh_token"]

        me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access}"})
        assert me.status_code == 200
        assert me.json()["email"] == email

        refresh_response = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
        assert refresh_response.status_code == 200, refresh_response.text
        new_refresh = refresh_response.json()["refresh_token"]

        logout = client.post("/api/v1/auth/logout", json={"refresh_token": new_refresh})
        assert logout.status_code == 204
    finally:
        _cleanup(email)


def test_wrong_password_and_validation_error():
    wrong = client.post("/api/v1/auth/login", json={
        "email": "admin@example.com",
        "password": "wrong-password",
    })
    assert wrong.status_code == 401
    assert wrong.json()["error"]["code"] == "AUTH_INVALID_CREDENTIALS"

    invalid = client.post("/api/v1/auth/register", json={
        "full_name": "",
        "email": "not-an-email",
        "password": "short",
    })
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "VALIDATION_ERROR"


def test_profile_and_password_change():
    email = f"phase2-profile-{uuid.uuid4().hex}@example.com"
    try:
        register = client.post("/api/v1/auth/register", json={
            "full_name": "Old Name",
            "email": email,
            "phone": None,
            "password": "StrongPass123!",
        })
        assert register.status_code == 201
        access = register.json()["access_token"]

        profile = client.patch(
            "/api/v1/auth/users/me",
            headers={"Authorization": f"Bearer {access}"},
            json={"full_name": "New Name", "phone": "+977-9870000001"},
        )
        assert profile.status_code == 200
        assert profile.json()["full_name"] == "New Name"

        changed = client.post(
            "/api/v1/auth/password/change",
            headers={"Authorization": f"Bearer {access}"},
            json={"current_password": "StrongPass123!", "new_password": "DifferentPass123!"},
        )
        assert changed.status_code == 204

        login = client.post("/api/v1/auth/login", json={
            "email": email,
            "password": "DifferentPass123!",
        })
        assert login.status_code == 200
    finally:
        _cleanup(email)


def test_role_dependency_and_login_rate_limit():
    citizen = User(id=901, full_name="Citizen", email="citizen-role@example.com", password_hash="x", role="CITIZEN", is_active=True)
    officer_dependency = require_roles("OFFICER")
    try:
        officer_dependency(citizen)
        assert False, "Citizen unexpectedly passed the OFFICER role dependency"
    except HTTPException as error:
        assert error.status_code == 403

    for _ in range(6):
        response = client.post("/api/v1/auth/login", json={
            "email": "admin@example.com",
            "password": "wrong-password",
        })
    assert response.status_code == 429
