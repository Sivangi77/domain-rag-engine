from fastapi.testclient import TestClient
from src.api import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chat_endpoint_returns_structured_payload():
    response = client.post(
        "/chat",
        json={"chat_id": "session-1", "query": "How is chunking configured?", "top_k": 3},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["chat_id"] == "session-1"
    assert "answer" in data
    assert isinstance(data["citations"], list)
    assert isinstance(data["related_queries"], list)