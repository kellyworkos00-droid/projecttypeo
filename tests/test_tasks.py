from datetime import datetime, timedelta, timezone
import os

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend import models
from backend.database import Base, get_db
from backend.main import app

TEST_DB_URL = "sqlite:///./test_kelly_os.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def setup_module(_):
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db


def teardown_module(_):
    app.dependency_overrides.clear()
    try:
        if os.path.exists("test_kelly_os.db"):
            os.remove("test_kelly_os.db")
    except Exception:
        pass


def test_create_and_read_tasks():
    client = TestClient(app)

    due_date = (datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=2)).isoformat()
    create_payload = {
        "title": "Write docs",
        "description": "Document Kelly OS usage",
        "status": "todo",
        "priority": "high",
        "due_date": due_date,
        "tags": ["docs"],
    }

    resp = client.post("/api/tasks", json=create_payload)
    assert resp.status_code == 201
    created = resp.json()
    assert created["title"] == "Write docs"
    assert created["priority"] == "high"

    list_resp = client.get("/api/tasks")
    assert list_resp.status_code == 200
    tasks = list_resp.json()
    assert any(task["title"] == "Write docs" for task in tasks)

    task_id = created["id"]
    get_resp = client.get(f"/api/tasks/{task_id}")
    assert get_resp.status_code == 200
    fetched = get_resp.json()
    assert fetched["id"] == task_id


def test_update_and_delete_task():
    client = TestClient(app)

    resp = client.post(
        "/api/tasks",
        json={"title": "Ship release", "status": "in_progress", "priority": "medium", "tags": []},
    )
    assert resp.status_code == 201
    task_id = resp.json()["id"]

    patch_resp = client.patch(f"/api/tasks/{task_id}/status", json={"status": "done"})
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "done"

    put_resp = client.put(
        f"/api/tasks/{task_id}",
        json={"priority": "high", "description": "Release candidate ready"},
    )
    assert put_resp.status_code == 200
    assert put_resp.json()["priority"] == "high"

    delete_resp = client.delete(f"/api/tasks/{task_id}")
    assert delete_resp.status_code == 204
    missing = client.get(f"/api/tasks/{task_id}")
    assert missing.status_code == 404
