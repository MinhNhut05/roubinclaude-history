# RoubinClaude

RoubinClaude is a local-first routing and control layer for Claude Code, built around a versioned Docker Compose stack and a Python control plane.

## Prerequisites

- Python 3.12 or newer
- `uv`
- Docker Engine with `docker compose`

## Bootstrap

1. Copy the env contract into a local runtime file:
   `cp .env.example .env`
2. Lock the local env file down before adding credentials:
   `chmod 600 .env`
3. Fill in the upstream credentials and any local port overrides in `.env`.
4. Install the Python workspace dependencies:
   `uv sync`
5. Validate the stack definition:
   `docker compose -f compose/docker-compose.yml config`
6. Start the local services:
   `docker compose -f compose/docker-compose.yml up -d`

The stack definition lives at `compose/docker-compose.yml`.

## Secret Handling

- Copy `.env.example` to `.env` and keep real credentials only in that local runtime file.
- Run `chmod 600 .env` before storing real keys so the file stays operator-only on the local machine.
- Do not export API keys in shell startup files such as `.zshrc`; keep `RAM_API_KEY`, `MGR_API_KEY`, and `LITELLM_MASTER_KEY` in `.env` instead.
- Grafana, Prometheus, LiteLLM, and the control plane are intentionally loopback-only defaults for v1 and should remain bound to `127.0.0.1` unless a later phase explicitly changes that policy.

## Services

After bootstrap, the local stack is intended to expose these loopback endpoints:

- LiteLLM proxy: `http://127.0.0.1:4000`
- Prometheus: `http://127.0.0.1:9090`
- Grafana: `http://127.0.0.1:3000`
- Control plane: `http://127.0.0.1:8000`

These services are intentionally loopback-only defaults for v1.
