import sqlite3
import pytest

import backend.activity_store as activity_store
import backend.admin_auth as admin_auth

from fastapi.testclient import TestClient
from backend.main import app


@pytest.fixture
def test_client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_admin.db"

    monkeypatch.setattr(activity_store, "DB_PATH", test_db)
    monkeypatch.setattr(
        admin_auth,
        "get_connection",
        activity_store.get_connection,
    )
    monkeypatch.setattr(
        admin_auth,
        "JWT_SECRET",
        "temporary-test-secret-32-bytes-minimum",
    )
    monkeypatch.setattr(
        admin_auth, "ADMIN_USERNAME", "existing_admin"
    )

    activity_store.initialize_activity_store()

    return TestClient(app), test_db


def admin_data():
    return {
        "full_name": "Test Admin",
        "email": "testadmin@example.com",
        "username": "new_test_admin",
        "password": "TestPassword123!",
        "confirm_password": "TestPassword123!",
    }


def test_admin_registration_without_token(test_client):
    client, _ = test_client

    response = client.post(
        "/admin/register", json=admin_data()
    )

    assert response.status_code == 201
    assert response.json()["message"] == (
        "Admin registered successfully"
    )


def test_password_is_hashed(test_client):
    client, test_db = test_client

    response = client.post(
        "/admin/register", json=admin_data()
    )
    assert response.status_code == 201

    with sqlite3.connect(test_db) as connection:
        stored_hash = connection.execute(
            "SELECT password_hash FROM admin_accounts "
            "WHERE username = ?",
            ("new_test_admin",),
        ).fetchone()[0]

    assert stored_hash != "TestPassword123!"
    assert admin_auth.password_hash.verify(
        "TestPassword123!", stored_hash
    )


def test_password_mismatch(test_client):
    client, _ = test_client
    data = admin_data()
    data["confirm_password"] = "DifferentPassword123!"

    response = client.post("/admin/register", json=data)

    assert response.status_code == 400


def test_short_password(test_client):
    client, _ = test_client
    data = admin_data()
    data["password"] = "short"
    data["confirm_password"] = "short"

    response = client.post("/admin/register", json=data)

    assert response.status_code == 400


def test_missing_required_field(test_client):
    client, _ = test_client
    data = admin_data()
    del data["email"]

    response = client.post("/admin/register", json=data)

    assert response.status_code == 422


def test_duplicate_username(test_client):
    client, _ = test_client
    data = admin_data()

    assert client.post(
        "/admin/register", json=data
    ).status_code == 201

    data["email"] = "another@example.com"

    response = client.post("/admin/register", json=data)

    assert response.status_code == 409


def test_duplicate_email(test_client):
    client, _ = test_client
    data = admin_data()

    assert client.post(
        "/admin/register", json=data
    ).status_code == 201

    data["username"] = "another_admin"

    response = client.post("/admin/register", json=data)

    assert response.status_code == 409


def test_registered_admin_can_login(test_client):
    client, _ = test_client

    assert client.post(
        "/admin/register", json=admin_data()
    ).status_code == 201

    response = client.post(
        "/admin/login",
        json={
            "username": "new_test_admin",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 200
    assert "access_token" in response.json()

    token = response.json()["access_token"]

    verify_response = client.get(
        "/admin/verify",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert verify_response.status_code == 200


def test_dashboard_requires_token(test_client):
    client, _ = test_client

    response = client.get("/admin/dashboard")

    assert response.status_code == 401


def test_dashboard_rejects_invalid_token(test_client):
    client, _ = test_client

    response = client.get(
        "/admin/dashboard",
        headers={"Authorization": "Bearer invalid_token"},
    )

    assert response.status_code == 401