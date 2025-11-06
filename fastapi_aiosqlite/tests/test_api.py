import os, importlib
from fastapi.testclient import TestClient

def test_crud(tmp_path, monkeypatch):
    # Ensure DB path is file-based (not :memory:) to persist across connections
    db_path = tmp_path / "guestbook_test.db"
    monkeypatch.setenv("SQLITE_PATH", str(db_path))

    # Import (or reload) app module after env is set
    mod = importlib.import_module("app_sqlite")
    importlib.reload(mod)
    app = mod.app

    with TestClient(app) as client:
        r = client.get("/reviews")
        assert r.status_code == 200
        assert r.json() == []

        r = client.post("/reviews", json={"author": "Bob", "text": "Hi"})
        assert r.status_code == 201
        data = r.json()
        assert "id" in data

        r = client.get("/reviews")
        assert r.status_code == 200
        assert len(r.json()) == 1
