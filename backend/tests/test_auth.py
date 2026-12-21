import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from starlette.middleware.sessions import SessionMiddleware

from backend.database import Base, get_db
from backend.models.user import User
from backend.routes.auth import router


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


app = FastAPI()
app.add_middleware(
    SessionMiddleware,
    secret_key="test-secret-key-for-testing-only",
)
app.include_router(router)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)

    with TestClient(app) as test_client:
        yield test_client

    Base.metadata.drop_all(bind=engine)


def register_user(client, username="testuser", email="test@example.com"):
    return client.post(
        "/auth/register",
        json={
            "full_name": "Test User",
            "username": username,
            "email": email,
            "password": "password123",
        },
    )


def test_successful_registration(client):
    response = register_user(client)

    assert response.status_code == 201
    assert response.json()["username"] == "testuser"
    assert "password_hash" not in response.json()


def test_duplicate_username(client):
    register_user(client)
    response = register_user(client, email="another@example.com")

    assert response.status_code == 409


def test_duplicate_email(client):
    register_user(client)
    response = register_user(client, username="anotheruser")

    assert response.status_code == 409


def test_successful_login(client):
    register_user(client)

    response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 200


def test_wrong_password(client):
    register_user(client)

    response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "wrongpassword",
        },
    )

    assert response.status_code == 401


def test_current_user(client):
    register_user(client)

    client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "password123",
        },
    )

    response = client.get("/auth/me")

    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"
    assert "password_hash" not in response.json()


def test_logout(client):
    register_user(client)

    client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "password123",
        },
    )

    response = client.post("/auth/logout")
    assert response.status_code == 200

    response = client.get("/auth/me")
    assert response.status_code == 401


def test_protected_endpoint_without_login(client):
    response = client.get("/auth/me")

    assert response.status_code == 401