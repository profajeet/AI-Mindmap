import json
import os
import pytest

from fastapi.testclient import TestClient

from backend.main import app
from backend.services.llm_service import get_llm_service
from unittest.mock import MagicMock, AsyncMock

VALID_SESSION = {
    "version": "1.0",
    "createdAt": "2025-05-09T14:32:00Z",
    "updatedAt": "2025-05-09T14:45:00Z",
    "sourceInfo": {
        "filename": "sales_report.xlsx",
        "source_type": "xlsx",
        "char_count": 3421,
    },
    "provider": "anthropic",
    "model": "claude-opus-4-5",
    "mapData": {
        "rootLabel": "Sales Report 2024",
        "topics": [
            {
                "title": "Revenue Trends",
                "color": "#7C6AF7",
                "points": [{"point": "Q4 peaked", "details": ["Dec highest"]}],
            }
        ],
    },
    "nodeStates": [
        {"id": "node-0", "collapsed": False, "x": 0, "y": 0},
        {"id": "node-1", "collapsed": True, "x": 220, "y": -80},
    ],
}


@pytest.fixture
def client():
    mock = MagicMock()
    mock.health_check = AsyncMock(return_value=True)
    mock.model = "anthropic/claude-opus-4-5"
    mock.api_base = None
    app.dependency_overrides[get_llm_service] = lambda: mock
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_export_returns_mindmap_file(client):
    resp = client.post("/export", json=VALID_SESSION)
    assert resp.status_code == 200
    assert "attachment" in resp.headers.get("content-disposition", "")
    assert ".mindmap" in resp.headers.get("content-disposition", "")
    data = json.loads(resp.content)
    assert data["version"] == "1.0"
    assert data["mapData"]["rootLabel"] == "Sales Report 2024"


def test_import_valid_mindmap(client, fixtures_dir):
    path = os.path.join(fixtures_dir, "sample.mindmap")
    with open(path, "rb") as f:
        resp = client.post("/import", files={"file": ("sample.mindmap", f, "application/json")})
    assert resp.status_code == 200
    data = resp.json()
    assert data["version"] == "1.0"


def test_import_corrupted_json(client):
    resp = client.post(
        "/import",
        files={"file": ("bad.mindmap", b"not valid json {{", "application/json")},
    )
    assert resp.status_code == 422


def test_import_wrong_version(client):
    session = dict(VALID_SESSION)
    session["version"] = "9.9"
    raw = json.dumps(session).encode()
    resp = client.post(
        "/import",
        files={"file": ("bad_ver.mindmap", raw, "application/json")},
    )
    assert resp.status_code == 400
