#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
REPO_ROOT=$(cd -- "${SCRIPT_DIR}/.." && pwd)

cd "${REPO_ROOT}"

if [[ ! -f ".env" ]]; then
  echo "Missing .env. Copy .env.example to .env and fill in the required credentials first." >&2
  exit 1
fi

if ! command -v docker >/dev/null 2>&1; then
  echo "Required command not found: docker" >&2
  exit 1
fi

if ! docker compose version >/dev/null 2>&1; then
  echo "Required command not found: docker compose" >&2
  exit 1
fi

if ! command -v curl >/dev/null 2>&1; then
  echo "Required command not found: curl" >&2
  exit 1
fi

set -a
. ".env"
set +a

: "${CONTROL_PLANE_PORT:=8000}"
: "${PROMETHEUS_PORT:=9090}"
: "${GRAFANA_PORT:=3000}"
: "${LITELLM_PORT:=4000}"
: "${LITELLM_MASTER_KEY:?LITELLM_MASTER_KEY must be set in .env}"

docker compose --env-file .env -f compose/docker-compose.yml ps

curl -fsS http://127.0.0.1:${CONTROL_PLANE_PORT}/healthz >/dev/null
echo "Control plane is healthy on 127.0.0.1:${CONTROL_PLANE_PORT}"

curl -fsS http://127.0.0.1:${PROMETHEUS_PORT}/-/ready >/dev/null
echo "Prometheus is ready on 127.0.0.1:${PROMETHEUS_PORT}"

curl -fsS http://127.0.0.1:${GRAFANA_PORT}/api/health >/dev/null
echo "Grafana is healthy on 127.0.0.1:${GRAFANA_PORT}"

curl -fsS -H "Authorization: Bearer ${LITELLM_MASTER_KEY}" http://127.0.0.1:${LITELLM_PORT}/v1/models >/dev/null
echo "LiteLLM is reachable on 127.0.0.1:${LITELLM_PORT}"
