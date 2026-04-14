FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.7.3 /uv /usr/local/bin/uv
COPY pyproject.toml README.md /app/
COPY src /app/src

RUN uv pip install --system .

EXPOSE 8000
