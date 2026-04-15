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
3. Fill in the upstream credentials and any local port overrides in `.env`, and replace the placeholder `GRAFANA_ADMIN_PASSWORD=change-me` value before running bootstrap.
4. Bootstrap the stack from the versioned script:
   `bash scripts/bootstrap.sh`

The bootstrap script runs `uv sync`, renders the Compose config to `/tmp/roubinclaude-compose.rendered.yml` with operator-only permissions, and starts the stack from `compose/docker-compose.yml`.

## Verification

Run the health-check script after bootstrap:

`bash scripts/healthcheck.sh`

Phase 1 is complete only when both scripts succeed on the same machine.

## Routing Baseline

Phase 2 fixes the default v1 route mapping in committed config instead of leaving it implicit in shell state or placeholder proxy aliases. These aliases are the only supported API-backed defaults for now:

| Tier | Mapping |
|------|---------|
| Opus | `Opus -> claude-opus-4-6 -> RAM -> claude-opus-4.6` |
| Sonnet | `Sonnet -> claude-sonnet-4-6 -> MGR -> cx/gpt-5.4` |
| Haiku | `Haiku -> claude-haiku-4-5 -> MGR -> cx/gpt-5.1-codex-mini-high` |

`/v1/models` reachability is not sufficient proof of usable inference. The public alias must stay aligned with a tested upstream model that can actually complete requests through LiteLLM.

The API-backed baseline uses a 6-attempt exponential retry contract with a 1-second initial delay and a 32-second cap before later phases make any failover decision from retry exhaustion.

## Wrapper Launch

Phase 2 introduces `rclaude` as the only supported launcher for API-backed Claude Code sessions. The wrapper reads the repo-local `.env` file, points Claude Code at the local LiteLLM proxy instead of a direct RAM or MGR upstream, and pins the committed default aliases for Opus, Sonnet, and Haiku at session startup.

Before running the wrapper, populate `.env` with `RAM_BASE_URL`, `RAM_API_KEY`, `MGR_BASE_URL`, `MGR_API_KEY`, and `LITELLM_MASTER_KEY`.

- `rclaude doctor` prints the effective proxy base URL, redacts `ANTHROPIC_API_KEY`, shows the pinned `claude-opus-4-6`, `claude-sonnet-4-6`, and `claude-haiku-4-5` aliases, and reports whether the `claude` executable is available on `PATH`.
- `rclaude launch` execs `claude` with `ANTHROPIC_BASE_URL`, `ANTHROPIC_API_KEY`, `ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL`, and `ANTHROPIC_DEFAULT_HAIKU_MODEL` set from the committed route contract.
- `bash scripts/routecheck.sh` sends real inference probes through the three default aliases so operators do not rely on `/v1/models` metadata alone.

## Secret Handling

- Copy `.env.example` to `.env` and keep real credentials only in that local runtime file.
- Run `chmod 600 .env` before storing real keys so the file stays operator-only on the local machine.
- Do not export API keys in shell startup files such as `.zshrc`; keep `RAM_API_KEY`, `MGR_API_KEY`, and `LITELLM_MASTER_KEY` in `.env` instead.
- Replace `GRAFANA_ADMIN_PASSWORD=change-me` in `.env` before bootstrap; the script rejects the placeholder password to avoid a known default admin credential.
- Grafana, Prometheus, LiteLLM, and the control plane are intentionally loopback-only defaults for v1 and should remain bound to `127.0.0.1` unless a later phase explicitly changes that policy.

## Services

After bootstrap, the local stack is intended to expose these loopback endpoints:

| Service | URL |
|---------|-----|
| LiteLLM proxy | `http://127.0.0.1:4000` |
| Prometheus | `http://127.0.0.1:9090` |
| Grafana | `http://127.0.0.1:3000` |
| Control plane | `http://127.0.0.1:8000` |

These services are intentionally loopback-only defaults for v1.

## Reinstall

Use this exact local reinstall flow on a clean checkout:

1. `cp .env.example .env`
2. `chmod 600 .env`
3. Fill in `RAM_BASE_URL`, `RAM_API_KEY`, `MGR_BASE_URL`, `MGR_API_KEY`, `LITELLM_MASTER_KEY`, `GRAFANA_ADMIN_USER`, and `GRAFANA_ADMIN_PASSWORD` in `.env`, and change the Grafana password from the placeholder value.
4. `bash scripts/bootstrap.sh`
5. `bash scripts/healthcheck.sh`
