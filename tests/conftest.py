import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.database import SessionLocal
from app.main import app
from app.models import AppUser
from app.security import hash_password


@pytest.fixture(scope="session", autouse=True)
def sync_test_passwords():
    db = SessionLocal()
    try:
        creds = {
            "admin": "Admin2026!",
            "kyrylenko": "Vyhovatel1",
            "buh_belyaieva": "Buh2026",
        }
        for login, pwd in creds.items():
            user = db.query(AppUser).filter(AppUser.login == login).first()
            if user:
                user.password_hash = hash_password(pwd)
        db.commit()
    finally:
        db.close()


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


def _auth_header(client: TestClient, username: str, password: str) -> dict[str, str]:
    res = client.post("/api/auth/token", data={"username": username, "password": password})
    assert res.status_code == 200
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="session")
def admin(client):
    return _auth_header(client, "admin", "Admin2026!")


@pytest.fixture(scope="session")
def educator(client):
    return _auth_header(client, "kyrylenko", "Vyhovatel1")


@pytest.fixture(scope="session")
def accountant(client):
    return _auth_header(client, "buh_belyaieva", "Buh2026")


@pytest.fixture(autouse=True)
def cleanup():
    db = SessionLocal()
    max_pay_id = db.scalar(text("SELECT COALESCE(MAX(id), 0) FROM payments"))
    db.close()
    yield
    db = SessionLocal()
    try:
        db.execute(text("DELETE FROM children WHERE last_name LIKE 'Тест%'"))
        db.execute(text("DELETE FROM parents WHERE last_name LIKE 'Тест%'"))
        db.execute(text("DELETE FROM attendance WHERE day = '2026-12-01'"))
        db.execute(text("DELETE FROM payments WHERE id > :mid"), {"mid": max_pay_id})
        db.commit()
    finally:
        db.close()