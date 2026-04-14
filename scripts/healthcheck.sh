#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
REPO_ROOT=$(cd -- "${SCRIPT_DIR}/.." && pwd)
ENV_FILE=".env"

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

wait_for_http() {
  local url="$1"
  local label="$2"
  shift 2

  for _ in {1..30}; do
    if curl -fsS "$@" "${url}" >/dev/null; then
      echo "${label}"
      return 0
    fi
    sleep 2
  done

  echo "Timed out waiting for ${url}" >&2
  return 1
}

cd "${REPO_ROOT}"

if [[ ! -f "${ENV_FILE}" ]]; then
  echo "Missing ${ENV_FILE}. Copy .env.example to ${ENV_FILE} and fill in the required credentials first." >&2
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

if ! command -v python3 >/dev/null 2>&1; then
  echo "Required command not found: python3" >&2
  exit 1
fi

CONTROL_PLANE_PORT="$(resolve_env_value CONTROL_PLANE_PORT 8000)"
PROMETHEUS_PORT="$(resolve_env_value PROMETHEUS_PORT 9090)"
GRAFANA_PORT="$(resolve_env_value GRAFANA_PORT 3000)"
LITELLM_PORT="$(resolve_env_value LITELLM_PORT 4000)"
LITELLM_MASTER_KEY="$(resolve_required_env_value LITELLM_MASTER_KEY)"

docker compose --env-file .env -f compose/docker-compose.yml ps

wait_for_http \
  "http://127.0.0.1:${CONTROL_PLANE_PORT}/healthz" \
  "Control plane is healthy on 127.0.0.1:${CONTROL_PLANE_PORT}"

wait_for_http \
  "http://127.0.0.1:${PROMETHEUS_PORT}/-/ready" \
  "Prometheus is ready on 127.0.0.1:${PROMETHEUS_PORT}"

wait_for_http \
  "http://127.0.0.1:${GRAFANA_PORT}/api/health" \
  "Grafana is healthy on 127.0.0.1:${GRAFANA_PORT}"

wait_for_http \
  "http://127.0.0.1:${LITELLM_PORT}/v1/models" \
  "LiteLLM is reachable on 127.0.0.1:${LITELLM_PORT}" \
  -H "Authorization: Bearer ${LITELLM_MASTER_KEY}"
