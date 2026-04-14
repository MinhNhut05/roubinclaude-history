#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
REPO_ROOT=$(cd -- "${SCRIPT_DIR}/.." && pwd)

COMPOSE_FILE="compose/docker-compose.yml"
ENV_FILE=".env"
RENDERED_COMPOSE="/tmp/roubinclaude-compose.rendered.yml"
VERIFY_AFTER_BOOTSTRAP=false

if [[ "${1:-}" == "--verify" ]]; then
  VERIFY_AFTER_BOOTSTRAP=true
elif [[ $# -gt 0 ]]; then
  echo "Unsupported argument: $1" >&2
  echo "Usage: bash scripts/bootstrap.sh [--verify]" >&2
  exit 1
fi

require_command() {
  local cmd="$1"

  if ! command -v "${cmd}" >/dev/null 2>&1; then
    echo "Required command not found: ${cmd}" >&2
    exit 1
  fi
}

cd "${REPO_ROOT}"

require_command uv
require_command docker
require_command curl

if ! docker compose version >/dev/null 2>&1; then
  echo "Required command not found: docker compose" >&2
  exit 1
fi

if [[ ! -f "${ENV_FILE}" ]]; then
  echo "Missing ${ENV_FILE}. Copy .env.example to .env and fill in the required credentials first." >&2
  exit 1
fi

set -a
. "${ENV_FILE}"
set +a

uv sync

docker compose --env-file .env -f compose/docker-compose.yml config >/tmp/roubinclaude-compose.rendered.yml
docker compose --env-file .env -f compose/docker-compose.yml up -d --build

echo "RoubinClaude stack is starting on localhost:"
echo "  LiteLLM: http://127.0.0.1:${LITELLM_PORT:-4000}"
echo "  Prometheus: http://127.0.0.1:${PROMETHEUS_PORT:-9090}"
echo "  Grafana: http://127.0.0.1:${GRAFANA_PORT:-3000}"
echo "  Control plane: http://127.0.0.1:${CONTROL_PLANE_PORT:-8000}"
echo "Rendered Compose config: ${RENDERED_COMPOSE}"

if [[ "${VERIFY_AFTER_BOOTSTRAP}" == "true" ]]; then
  if [[ ! -f scripts/healthcheck.sh ]]; then
    echo "Verification requested, but scripts/healthcheck.sh does not exist yet." >&2
    exit 1
  fi

  bash scripts/healthcheck.sh
fi
