from pathlib import Path
import sys
import io

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from illi_ai.app import app, load_trained


def test_dashboard_and_status():
    client = app.test_client()

    assert client.get("/").status_code == 200
    response = client.get("/api/status")
    assert response.status_code == 200
    assert response.get_json()["name"] == "ILLI AI"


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
    assert founder["location"] == "Lahore, Punjab, Pakistan"
    assert "n8n" in founder["title"].lower()
    assert founder["experience"]
    assert founder["education"]
    assert founder["certifications"]
    assert load_trained()["inverted"]


def test_safe_api_endpoints():
    client = app.test_client()
    routes = (
        "/api/status",
        "/api/system",
        "/api/system/processes",
        "/api/tasks",
        "/api/habits",
        "/api/goals",
        "/api/health",
        "/api/memory",
        "/api/notes",
        "/api/vision/status",
        "/api/books",
        "/api/knowledge",
        "/api/knowledge/random",
        "/api/founder",
        "/api/settings",
        "/api/chat/history",
    )

    for route in routes:
        assert client.get(route).status_code == 200, route

    assert client.post("/api/command", json={"command": "hello"}).status_code == 200


def test_vision_status_reports_yolo_or_fallback():
    client = app.test_client()
    response = client.get("/api/vision/status")
    assert response.status_code == 200
    data = response.get_json()
    assert data["opencv_installed"] is True
    assert data["model"] in ("YOLO26n", "OpenCV Haar")
    assert "detections" in data["state"]


def test_power_actions_remain_disabled():
    client = app.test_client()

    response = client.post("/api/system/action", json={"action": "shutdown"})

    assert response.status_code == 400
    assert response.get_json()["ok"] is False


def test_invalid_json_configuration_falls_back(tmp_path, monkeypatch):
    from illi_ai import app as app_module

    invalid = tmp_path / "invalid.json"
    invalid.write_text("{not valid json", encoding="utf-8")
    assert app_module.load_json(invalid, {"safe": True}) == {"safe": True}


def test_pdf_upload_rejects_non_pdf():
    client = app.test_client()
    response = client.post(
        "/api/books/upload",
        data={"file": (io.BytesIO(b"not a pdf"), "notes.txt")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 400
    assert "PDF" in response.get_json()["error"]


def test_pdf_upload_rejects_missing_file():
    client = app.test_client()
    response = client.post("/api/books/upload", data={}, content_type="multipart/form-data")
    assert response.status_code == 400
    assert "No file" in response.get_json()["error"]


def test_pdf_upload_collision_creates_unique_filename(tmp_path, monkeypatch):
    from illi_ai import app as app_module

    monkeypatch.setattr(app_module, "BOOKS_DIR", tmp_path)
    monkeypatch.setattr(
        app_module,
        "extract_pdf_text",
        lambda _path: ([{"page": 1, "text": "Test PDF text"}], None),
    )
    client = app.test_client()

    first = client.post(
        "/api/books/upload",
        data={"file": (io.BytesIO(b"%PDF-1.4 test"), "same.pdf")},
        content_type="multipart/form-data",
    )
    second = client.post(
        "/api/books/upload",
        data={"file": (io.BytesIO(b"%PDF-1.4 test"), "same.pdf")},
        content_type="multipart/form-data",
    )

    assert first.status_code == 201
    assert second.status_code == 201
    assert (tmp_path / "same.pdf").exists()
    assert (tmp_path / "same_2.pdf").exists()


def test_remote_access_requires_explicit_token(monkeypatch):
    monkeypatch.setenv("ILLI_ALLOW_REMOTE", "1")
    monkeypatch.delenv("ILLI_AUTH_TOKEN", raising=False)
    client = app.test_client()
    assert client.get("/api/status").status_code == 403


def test_remote_access_accepts_bearer_token(monkeypatch):
    monkeypatch.setenv("ILLI_ALLOW_REMOTE", "1")
    monkeypatch.setenv("ILLI_AUTH_TOKEN", "test-token")
    client = app.test_client()
    assert client.get("/api/status").status_code == 401
    response = client.get(
        "/api/status",
        headers={"Authorization": "Bearer test-token"},
    )
    assert response.status_code == 200


def test_remote_access_accepts_login_session(monkeypatch):
    monkeypatch.setenv("ILLI_ALLOW_REMOTE", "1")
    monkeypatch.setenv("ILLI_AUTH_TOKEN", "test-token")
    client = app.test_client()
    login = client.post("/api/auth/login", json={"token": "test-token"})
    assert login.status_code == 200
    assert client.get("/api/status").status_code == 200


def test_remote_access_rejects_unicode_token_without_crash(monkeypatch):
    monkeypatch.setenv("ILLI_ALLOW_REMOTE", "1")
    monkeypatch.setenv("ILLI_AUTH_TOKEN", "test-token")
    client = app.test_client()
    login = client.post("/api/auth/login", json={"token": "ü"})
    assert login.status_code == 401


def test_system_status_handles_missing_battery(monkeypatch):
    from illi_ai import app as app_module

    monkeypatch.setattr(app_module.psutil, "sensors_battery", lambda: (_ for _ in ()).throw(FileNotFoundError()))
    status = app_module.system_status()
    assert status["available"] is True
    assert status["battery"] == {"percent": None, "plugged": None}
