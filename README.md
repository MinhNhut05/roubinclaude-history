# RoubinClaude

RoubinClaude is a local-first routing and control layer for Claude Code, built around a versioned Docker Compose stack and a Python control plane.

## Prerequisites

- Python 3.12 or newer
- `uv`
- Docker Engine with `docker compose`

## Bootstrap

1. Copy the env contract into a local runtime file:
   `cp .env.example .env`
2. Fill in the upstream credentials and any local port overrides in `.env`.
3. Install the Python workspace dependencies:
   `uv sync`
4. Validate the stack definition:
   `docker compose -f compose/docker-compose.yml config`
5. Start the local services:
   `docker compose -f compose/docker-compose.yml up -d`

The stack definition lives at `compose/docker-compose.yml`.

## Services

After bootstrap, the local stack is intended to expose these loopback endpoints:

- LiteLLM proxy: `http://127.0.0.1:4000`
- Prometheus: `http://127.0.0.1:9090`
- Grafana: `http://127.0.0.1:3000`
- Control plane: `http://127.0.0.1:8000`
