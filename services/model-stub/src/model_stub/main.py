"""Model stub: a fake AI model server for local development and tests.

It answers in the same shape as the Anthropic Messages API, but always with
the same fixed text, so tests are free, fast and work offline (ADR 0011, 0012).
A test can ask for a "bad day" with the x-stub-mode header.
"""

from typing import Annotated, Any, Literal

from fastapi import FastAPI, Header, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI(title="OmniAgent-Commerce Model Stub")

FIXED_REPLY = "This is a fixed reply from the model stub."

# How the stub should behave on this request. A test picks one with the
# "x-stub-mode" header; with no header the stub behaves normally.
StubMode = Literal["normal", "truncated", "rate_limit"]


class Message(BaseModel):
    """One message in the conversation (who said it, and what)."""

    role: str
    content: str | list[dict[str, Any]]


class MessagesRequest(BaseModel):
    """What a caller sends: which model, a reply length limit, the conversation."""

    model: str
    max_tokens: int
    messages: list[Message]


@app.exception_handler(RequestValidationError)
async def bad_request_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Answer a broken request the way the real API does: 400 invalid_request_error."""
    return JSONResponse(
        status_code=400,
        content={
            "type": "error",
            "error": {
                "type": "invalid_request_error",
                "message": "Stub: the request is missing fields or has wrong types.",
            },
        },
    )


@app.get("/health")
def health() -> dict[str, str]:
    """Tell callers the stub is alive."""
    return {"status": "ok"}


@app.post("/v1/messages", response_model=None)
def create_message(
    request: MessagesRequest,
    x_stub_mode: Annotated[StubMode, Header()] = "normal",
) -> dict[str, Any] | JSONResponse:
    """Pretend to be the model. The x-stub-mode header can ask for a bad day."""
    if x_stub_mode == "rate_limit":
        return JSONResponse(
            status_code=429,
            headers={"retry-after": "1"},
            content={
                "type": "error",
                "error": {
                    "type": "rate_limit_error",
                    "message": "Stub: rate limit reached on purpose.",
                },
            },
        )

    text = FIXED_REPLY
    stop_reason = "end_turn"
    if x_stub_mode == "truncated":
        text = FIXED_REPLY[: len(FIXED_REPLY) // 2]
        stop_reason = "max_tokens"

    return {
        "id": "msg_stub_0001",
        "type": "message",
        "role": "assistant",
        "model": request.model,
        "content": [{"type": "text", "text": text}],
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }
