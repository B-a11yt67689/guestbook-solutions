import os, importlib, pytest
from fastapi.testclient import TestClient

DATABASE_URL = os.getenv("DATABASE_URL")

@pytest.mark.skipif(not DATABASE_URL, reason="DATABASE_URL not set")
def test_crud_postgres():
    mod = importlib.import_module("app_postgres")
    # Module reads env at import; ensure DATABASE_URL is set before running pytest.
    app = mod.app
    with TestClient(app) as client:
        r = client.get("/reviews")
        assert r.status_code == 200

        r = client.post("/reviews", json={"author": "PG", "text": "Hello"})
        assert r.status_code == 201
        rid = r.json()["id"]
        assert isinstance(rid, int)

        r = client.get("/reviews")
        assert r.status_code == 200
        assert any(item["id"] == rid for item in r.json())
