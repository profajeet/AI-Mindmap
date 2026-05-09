import json
import os
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from fastapi.testclient import TestClient

from backend.main import app
from backend.services.llm_service import get_llm_service

VALID_LLM_RESPONSE = json.dumps({
    "rootLabel": "Sales Overview",
    "topics": [
        {
            "title": "Revenue Trends",
            "points": [{"point": "Q4 peak", "details": ["December highest"]}],
        },
        {
            "title": "Product Mix",
            "points": [{"point": "Widget A leads", "details": []}],
        },
    ],
})


def _mock_llm():
    svc = MagicMock()
    svc.generate = AsyncMock(return_value=VALID_LLM_RESPONSE)
    svc.provider = "anthropic"
    svc.model_name = "claude-opus-4-5"
    svc.model = "anthropic/claude-opus-4-5"
    svc.api_base = None
    return svc


@pytest.fixture
def client():
    mock = _mock_llm()
    app.dependency_overrides[get_llm_service] = lambda: mock
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_upload_xlsx(client, fixtures_dir):
    path = os.path.join(fixtures_dir, "sample.xlsx")
    with open(path, "rb") as f:
        resp = client.post("/upload", files={"file": ("sample.xlsx", f, "application/octet-stream")})
    assert resp.status_code == 200
    data = resp.json()
    assert "rootLabel" in data
    assert "topics" in data


def test_upload_docx(client, fixtures_dir):
    path = os.path.join(fixtures_dir, "sample.docx")
    with open(path, "rb") as f:
        resp = client.post("/upload", files={"file": ("sample.docx", f, "application/octet-stream")})
    assert resp.status_code == 200


def test_upload_pdf(client, fixtures_dir):
    path = os.path.join(fixtures_dir, "sample.pdf")
    with open(path, "rb") as f:
        resp = client.post("/upload", files={"file": ("sample.pdf", f, "application/octet-stream")})
    assert resp.status_code == 200


def test_upload_text(client):
    resp = client.post("/upload", data={"text_input": "Title\n\n" + "Word " * 60})
    assert resp.status_code == 200


def test_upload_unsupported_type(client):
    resp = client.post("/upload", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert resp.status_code == 400


def test_upload_file_too_large(client):
    big = b"x" * (21 * 1024 * 1024)
    resp = client.post("/upload", files={"file": ("big.xlsx", big, "application/octet-stream")})
    assert resp.status_code == 413


def test_upload_both_inputs(client, fixtures_dir):
    path = os.path.join(fixtures_dir, "sample.pdf")
    with open(path, "rb") as f:
        resp = client.post(
            "/upload",
            files={"file": ("sample.pdf", f, "application/octet-stream")},
            data={"text_input": "some text"},
        )
    assert resp.status_code == 400


def test_upload_no_input(client):
    resp = client.post("/upload")
    assert resp.status_code == 400
