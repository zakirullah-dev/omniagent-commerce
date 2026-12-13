"""Model stub: a fake AI model server for local development and tests.

It answers in the same shape as the Anthropic Messages API, but always with
the same fixed text, so tests are free, fast and work offline (ADR 0011, 0012).
"""

from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="OmniAgent-Commerce Model Stub")

FIXED_REPLY = "This is a fixed reply from the model stub."


class Message(BaseModel):
    """One message in the conversation (who said it, and what)."""

    role: str
    content: str | list[dict[str, Any]]


class MessagesRequest(BaseModel):
    """What a caller sends: which model, a reply length limit, the conversation."""

    model: str
    max_tokens: int
    messages: list[Message]


@app.get("/health")
def health() -> dict[str, str]:
    """Tell callers the stub is alive."""
    return {"status": "ok"}


@app.post("/v1/messages")
def create_message(request: MessagesRequest) -> dict[str, Any]:
    """Pretend to be the model: always return the same fixed answer."""
    return {
        "id": "msg_stub_0001",
        "type": "message",
        "role": "assistant",
        "model": request.model,
        "content": [{"type": "text", "text": FIXED_REPLY}],
        "stop_reason": "end_turn",
        "stop_sequence": None,
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }
