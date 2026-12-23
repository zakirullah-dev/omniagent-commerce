FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /bin/uv

WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY services ./services 
COPY packages ./packages
RUN uv sync --locked --no-dev --package model-stub

EXPOSE 8000
CMD [".venv/bin/uvicorn", "model_stub.main:app", "--host", "0.0.0.0", "--port", "8000"]