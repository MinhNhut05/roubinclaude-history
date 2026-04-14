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

env_value() {
  ENV_FILE_PATH="${ENV_FILE}" python3 - "$1" <<'PY'
import sys
import os
from pathlib import Path

key = sys.argv[1]
for raw in Path(os.environ["ENV_FILE_PATH"]).read_text().splitlines():
    line = raw.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    name, value = line.split("=", 1)
    if name == key:
        print(value)
        break
PY
}

resolve_env_value() {
  local key="$1"
  local default="$2"
  local value

  value="$(env_value "${key}")"
  if [[ -n "${value}" ]]; then
    printf '%s' "${value}"
    return
  fi

  value="${!key:-}"
  if [[ -n "${value}" ]]; then
    printf '%s' "${value}"
    return
  fi

  printf '%s' "${default}"
}

resolve_required_env_value() {
  local key="$1"
  local value

  value="$(env_value "${key}")"
  if [[ -n "${value}" ]]; then
    printf '%s' "${value}"
    return
  fi

  value="${!key:-}"
  if [[ -n "${value}" ]]; then
    printf '%s' "${value}"
    return
  fi

  echo "${key} must be set in ${ENV_FILE}" >&2
  exit 1
}

require_changed_placeholder() {
  local key="$1"
  local forbidden="$2"
  local value

  value="$(resolve_required_env_value "${key}")"
  if [[ "${value}" == "${forbidden}" ]]; then
    echo "${key} must not use the placeholder value '${forbidden}' in ${ENV_FILE}" >&2
    exit 1
  fi
}

cd "${REPO_ROOT}"

require_command uv
require_command docker
require_command python3

if ! docker compose version >/dev/null 2>&1; then
  echo "Required command not found: docker compose" >&2
  exit 1
fi

if [[ ! -f "${ENV_FILE}" ]]; then
  echo "Missing ${ENV_FILE}. Copy .env.example to .env and fill in the required credentials first." >&2
  exit 1
fi

LITELLM_PORT="$(resolve_env_value LITELLM_PORT 4000)"
PROMETHEUS_PORT="$(resolve_env_value PROMETHEUS_PORT 9090)"
GRAFANA_PORT="$(resolve_env_value GRAFANA_PORT 3000)"
CONTROL_PLANE_PORT="$(resolve_env_value CONTROL_PLANE_PORT 8000)"

for key in RAM_BASE_URL RAM_API_KEY MGR_BASE_URL MGR_API_KEY LITELLM_MASTER_KEY; do
  resolve_required_env_value "${key}" >/dev/null
done
require_changed_placeholder GRAFANA_ADMIN_PASSWORD change-me

uv sync

rm -f "${RENDERED_COMPOSE}"
( umask 077 && docker compose --env-file .env -f compose/docker-compose.yml config >"${RENDERED_COMPOSE}" )
docker compose --env-file .env -f compose/docker-compose.yml up -d --build

echo "RoubinClaude stack is starting on localhost:"
echo "  LiteLLM: http://127.0.0.1:${LITELLM_PORT:-4000}"
echo "  Prometheus: http://127.0.0.1:${PROMETHEUS_PORT:-9090}"
echo "  Grafana: http://127.0.0.1:${GRAFANA_PORT:-3000}"
echo "  Control plane: http://127.0.0.1:${CONTROL_PLANE_PORT:-8000}"
echo "Rendered Compose config: ${RENDERED_COMPOSE}"

if [[ "${VERIFY_AFTER_BOOTSTRAP}" == "true" ]]; then
  require_command curl

  if [[ ! -f scripts/healthcheck.sh ]]; then
    echo "Verification requested, but scripts/healthcheck.sh does not exist yet." >&2
    exit 1
  fi

  echo "Waiting for stack services to become ready before finishing verification..."
  bash scripts/healthcheck.sh
fi
