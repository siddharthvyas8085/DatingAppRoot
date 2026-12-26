from fastapi.testclient import TestClient

from app.core.security import create_access_token, hash_password
from app.main import app
from app.repositories.csv_repository import CSVRepository
from scripts.provision_dev_admin import provision_dev_admin


client = TestClient(app)


def test_admin_route_provides_access_to_admin_users(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")

    repo = CSVRepository()
    admin_user = repo.create_user(
        email="admin-seed@example.test",
        password_hash=hash_password("StrongDevAdminPass!123"),
        role="admin",
        is_test_data=True,
    )

    token = create_access_token(admin_user["id"])
    response = client.get(
        "/admin/health",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_non_admin_user_is_forbidden_from_admin_routes(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")

    repo = CSVRepository()
    user = repo.create_user(
        email="regular-user@example.test",
        password_hash=hash_password("StrongUserPass!123"),
        role="user",
        is_test_data=True,
    )

    token = create_access_token(user["id"])
    response = client.get(
        "/admin/users",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"


def test_unauthenticated_user_is_rejected_from_admin_routes(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")

    response = client.get("/admin/users")

    assert response.status_code == 401


def test_admin_users_route_does_not_expose_password_hashes(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")

    repo = CSVRepository()
    admin_user = repo.create_user(
        email="admin-seed@example.test",
        password_hash=hash_password("StrongDevAdminPass!123"),
        role="admin",
        is_test_data=True,
    )
    repo.create_user(
        email="regular-user@example.test",
        password_hash=hash_password("StrongUserPass!123"),
        role="user",
        is_test_data=True,
    )

    token = create_access_token(admin_user["id"])
    response = client.get(
        "/admin/users",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    users = response.json()["users"]
    assert users
    assert all("password_hash" not in user for user in users)


def test_provision_dev_admin_is_idempotent(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DATINGAPP_ADMIN_EMAIL", "admin@example.test")
    monkeypatch.setenv("DATINGAPP_ADMIN_PASSWORD", "StrongDevAdminPass!123")

    first = provision_dev_admin()
    second = provision_dev_admin()

    assert first["status"] == "created"
    assert second["status"] == "exists"
    assert first["id"] == second["id"]


def test_provision_dev_admin_refuses_production(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("DATINGAPP_ADMIN_EMAIL", "admin@example.test")
    monkeypatch.setenv("DATINGAPP_ADMIN_PASSWORD", "StrongDevAdminPass!123")

    try:
        provision_dev_admin()
    except ValueError as error:
        assert "production" in str(error).lower()
    else:
        raise AssertionError("Expected production admin provisioning to fail")
