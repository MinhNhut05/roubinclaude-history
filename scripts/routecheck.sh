#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
REPO_ROOT=$(cd -- "${SCRIPT_DIR}/.." && pwd)
ENV_FILE="${REPO_ROOT}/.env"

env_value() {
  ENV_FILE_PATH="${ENV_FILE}" python3 - "$1" <<'PY'
import os
import sys
from pathlib import Path

key = sys.argv[1]
for raw in Path(os.environ["ENV_FILE_PATH"]).read_text(encoding="utf-8").splitlines():
    line = raw.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    name, value = line.split("=", 1)
    name = name.removeprefix("export ").strip()
    if name == key:
        print(value.strip().strip("'").strip('"'))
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

require_command() {
  local command_name="$1"

  if ! command -v "${command_name}" >/dev/null 2>&1; then
    echo "Required command not found: ${command_name}" >&2
    exit 1
  fi
}

check_route() {
  local model="$1"
  local payload
  local response

  payload="$(printf '{"model":"%s","messages":[{"role":"user","content":"reply with ok"}],"max_tokens":16}' "${model}")"
  response="$(
    curl -fsS \
      "http://127.0.0.1:${LITELLM_PORT}/v1/chat/completions" \
      -H "Authorization: Bearer ${LITELLM_MASTER_KEY}" \
      -H "Content-Type: application/json" \
      -d "${payload}"
  )"

  RESPONSE="${response}" python3 - <<'PY'
import json
import os
import sys

body = json.loads(os.environ["RESPONSE"])
choices = body.get("choices")
if not isinstance(choices, list) or not choices:
    sys.exit("LiteLLM response did not include choices")
PY

  case "${model}" in
    "claude-opus-4-6")
      echo "PASS claude-opus-4-6 -> ram"
      ;;
    "claude-sonnet-4-6")
      echo "PASS claude-sonnet-4-6 -> mgr"
      ;;
    "claude-haiku-4-5")
      echo "PASS claude-haiku-4-5 -> mgr"
      ;;
    *)
      echo "Unexpected model: ${model}" >&2
      exit 1
      ;;
  esac
}

if [[ ! -f "${ENV_FILE}" ]]; then
  echo "Missing ${ENV_FILE}. Copy .env.example to .env and fill in the required credentials first." >&2
  exit 1
fi

require_command curl
require_command python3

cd "${REPO_ROOT}"

LITELLM_PORT="$(resolve_env_value LITELLM_PORT 4000)"
LITELLM_MASTER_KEY="$(resolve_required_env_value LITELLM_MASTER_KEY)"

check_route "claude-opus-4-6"
check_route "claude-sonnet-4-6"
check_route "claude-haiku-4-5"
