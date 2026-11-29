from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from illi_ai.app import app, load_trained


def test_dashboard_and_status():
    client = app.test_client()

    assert client.get("/").status_code == 200
    response = client.get("/api/status")
    assert response.status_code == 200
    assert response.get_json()["name"] == "Illi"


def test_task_validation_and_crud():
    client = app.test_client()

    missing_title = client.post("/api/tasks", json={})
    assert missing_title.status_code == 400

    created = client.post("/api/tasks", json={"title": "Test task", "priority": "high"})
    assert created.status_code == 201
    task = created.get_json()
    assert task["title"] == "Test task"

    completed = client.post(f"/api/tasks/{task['id']}/complete")
    assert completed.status_code == 200
    assert completed.get_json()["completed"] is True

    deleted = client.delete(f"/api/tasks/{task['id']}")
    assert deleted.status_code == 200


def test_bundled_application_resources():
    client = app.test_client()

    knowledge = client.get("/api/knowledge").get_json()
    founder = client.get("/api/founder").get_json()

    assert knowledge["count"] > 0
    assert founder["name"] == "Muhammad Farhan"
    assert load_trained()["inverted"]
