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
    assert response.status_code == 400
    assert response.json() == {
        "type": "error",
        "error": {
            "type": "invalid_request_error",
            "message": "Stub: the request is missing fields or has wrong types.",
        },
    }


REQUEST = {
    "model": "claude-test",
    "max_tokens": 100,
    "messages": [{"role": "user", "content": "Hello"}],
}


def test_normal_mode_finishes_cleanly() -> None:
    response = client.post("/v1/messages", json=REQUEST, headers={"x-stub-mode": "normal"})
    assert response.status_code == 200
    assert response.json()["stop_reason"] == "end_turn"


def test_truncated_mode_cuts_the_answer_off() -> None:
    response = client.post("/v1/messages", json=REQUEST, headers={"x-stub-mode": "truncated"})
    assert response.status_code == 200
    body = response.json()
    assert body["stop_reason"] == "max_tokens"
    assert body["content"][0]["text"] != FIXED_REPLY


def test_rate_limit_mode_returns_429() -> None:
    response = client.post("/v1/messages", json=REQUEST, headers={"x-stub-mode": "rate_limit"})
    assert response.status_code == 429
    assert response.headers["retry-after"] == "1"
    assert response.json() == {
        "type": "error",
        "error": {
            "type": "rate_limit_error",
            "message": "Stub: rate limit reached on purpose.",
        },
    }
