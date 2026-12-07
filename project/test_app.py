from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_northstar_question_returns_grounded_answer():
    response = client.post("/chat", json={"message": "What is Northstar renewal risk?"})
    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "account_renewal"
    assert body["confidence"] >= 0.8
    assert "account-northstar" in body["sources"]
    assert body["tool_calls"]


def test_low_confidence_request_escalates():
    response = client.post("/chat", json={"message": "Tell me about an unrelated topic"})
    body = response.json()
    assert body["confidence"] < 0.8
    assert "human reviewer" in body["answer"]
