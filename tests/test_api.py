import pytest
from fastapi.testclient import TestClient
from api.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "NotebookLM" in data["message"]


def test_list_documents_empty():
    response = client.get("/api/documents")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_chat_no_docs():
    response = client.post(
        "/api/chat",
        json={"query": "test question"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "sources" in data
