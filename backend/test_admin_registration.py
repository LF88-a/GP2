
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
        admin_auth, "get_connection", activity_store.get_connection
    )
    monkeypatch.setattr(
        admin_auth, "JWT_SECRET",
        "temporary-test-secret-32-bytes-minimum"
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
    response = client.post("/admin/register", json=admin_data())
    assert response.status_code == 201


def test_password_is_hashed(test_client):
    client, db = test_client
    client.post("/admin/register", json=admin_data())

    with sqlite3.connect(db) as conn:
        stored = conn.execute(
            "SELECT password_hash FROM admin_accounts WHERE username=?",
            ("new_test_admin",)
        ).fetchone()[0]

    assert stored != "TestPassword123!"
    assert admin_auth.password_hash.verify("TestPassword123!", stored)


def test_password_mismatch(test_client):
    client, _ = test_client
    data = admin_data()
    data["confirm_password"] = "DifferentPassword123!"
    assert client.post("/admin/register", json=data).status_code == 400


def test_short_password(test_client):
    client, _ = test_client
    data = admin_data()
    data["password"] = "short"
    data["confirm_password"] = "short"
    assert client.post("/admin/register", json=data).status_code == 400


def test_missing_required_field(test_client):
    client, _ = test_client
    data = admin_data()
    del data["email"]
    assert client.post("/admin/register", json=data).status_code == 422


def test_duplicate_username(test_client):
    client, _ = test_client
    data = admin_data()
    client.post("/admin/register", json=data)
    data["email"] = "another@example.com"
    assert client.post("/admin/register", json=data).status_code == 409


def test_duplicate_email(test_client):
    client, _ = test_client
    data = admin_data()
    client.post("/admin/register", json=data)
    data["username"] = "another_admin"
    assert client.post("/admin/register", json=data).status_code == 409


def test_registered_admin_can_login(test_client):
    client, _ = test_client
    client.post("/admin/register", json=admin_data())

    response = client.post("/admin/login", json={
        "username": "new_test_admin",
        "password": "TestPassword123!",
    })

    assert response.status_code == 200
    token = response.json()["access_token"]

    verify = client.get(
        "/admin/verify",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert verify.status_code == 200


def test_dashboard_requires_token(test_client):
    client, _ = test_client
    assert client.get("/admin/dashboard").status_code == 401


def test_dashboard_rejects_invalid_token(test_client):
    client, _ = test_client
    response = client.get(
        "/admin/dashboard",
        headers={"Authorization": "Bearer invalid_token"}
    )
    assert response.status_code == 401


def test_reports_requires_token(test_client):
    client, _ = test_client
    assert client.get("/admin/reports").status_code == 401


def test_verify_requires_token(test_client):
    client, _ = test_client
    assert client.get("/admin/verify").status_code == 401


def test_reports_rejects_invalid_token(test_client):
    client, _ = test_client
    response = client.get(
        "/admin/reports",
        headers={"Authorization": "Bearer invalid_token"}
    )
    assert response.status_code == 401
