from fastapi.testclient import TestClient

from model_stub.main import FIXED_REPLY, app

client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_messages_returns_fixed_reply() -> None:
    request = {
        "model": "claude-test",
        "max_tokens": 100,
        "messages": [{"role": "user", "content": "Do you have this shoe in size 42?"}],
    }
    response = client.post("/v1/messages", json=request)
    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "assistant"
    assert body["model"] == "claude-test"
    assert body["content"][0]["text"] == FIXED_REPLY


def test_messages_rejects_bad_request() -> None:
    response = client.post("/v1/messages", json={"model": "claude-test"})
    assert response.status_code == 422
