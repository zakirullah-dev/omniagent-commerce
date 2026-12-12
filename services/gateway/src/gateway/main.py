"""Gateway service: the front door (edge API) of OmniAgent-Commerce."""

from fastapi import FastAPI

app = FastAPI(title="OmniAgent-Commerce Gateway")


@app.get("/health")
def health() -> dict[str, str]:
    """Tell callers the service is alive."""
    return {"status": "ok"}
