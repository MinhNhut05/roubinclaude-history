---
phase: 01-local-stack-foundation
plan: "02"
subsystem: infra
tags: [docker-compose, litellm, prometheus, grafana, security, env]
requires:
  - phase: 01-local-stack-foundation/01-01
    provides: Compose scaffold, env contract, and versioned service configuration paths
provides:
  - Loopback-only published ports and explicit repo-root `.env` loading for local operator services
  - Env-backed LiteLLM upstream secrets with committed Prometheus and Grafana provisioning defaults
  - Ignore rules and operator documentation that keep local secrets and runtime state out of source control
affects: [02-liteLLM-routing-baseline, 03-session-and-profile-core, 06-observability-and-operations]
tech-stack:
  added: []
  patterns: [optional env_file bootstrap, loopback-only operator surfaces, config-as-code observability provisioning]
key-files:
  created:
    - .gitignore
    - .planning/phases/01-local-stack-foundation/01-02-SUMMARY.md
  modified:
    - compose/docker-compose.yml
    - .env.example
    - config/litellm/config.yaml
    - config/prometheus/prometheus.yml
    - config/grafana/provisioning/datasources/prometheus.yml
    - config/grafana/provisioning/dashboards/dashboards.yml
    - README.md
key-decisions:
  - "Made Compose env_file loading optional on first render so docker compose config works before the operator creates .env."
  - "Removed duplicated LiteLLM secret mapping from Compose and relied on env-backed references in config/litellm/config.yaml."
  - "Documented chmod-protected .env handling and shell-export prohibitions in README so secret hygiene is explicit."
patterns-established:
  - "Runtime contract: operator-local secrets live in repo-root .env and are injected into services via env_file."
  - "Operator-facing services remain bound to 127.0.0.1 by default."
  - "Prometheus and Grafana provisioning details stay in committed config files under config/."
requirements-completed: [SEC-01, SEC-02]
duration: 4m 42s
completed: 2026-04-14
---

# Phase 01 Plan 02: Local Stack Foundation Summary

**Loopback-only Compose defaults, env-backed LiteLLM secrets, and operator-safe `.env` handling for the local stack**

## Performance

- **Duration:** 4m 42s
- **Started:** 2026-04-14T14:48:10+07:00
- **Completed:** 2026-04-14T14:52:52+07:00
- **Tasks:** 3
- **Files modified:** 8

## Accomplishments

- Added explicit repo-root `.env` loading to LiteLLM, Grafana, and the control plane while keeping all published ports on loopback.
- Consolidated gateway and observability behavior into versioned config files with env-backed LiteLLM upstreams and committed Prometheus/Grafana provisioning metadata.
- Added ignore rules and README guidance so operator-local secrets and runtime state stay out of git and out of shell startup files.

## Task Commits

Each task was committed atomically:

1. **Task 1: Lock every host-exposed service to loopback and wire env-file loading** - `f05b32f` (feat)
2. **Task 2: Move secret and provisioning behavior into versioned config files** - `a3c465d` (feat)
3. **Task 3: Protect local secrets from source control and document operator-safe conventions** - `2d48538` (chore)

**Plan metadata:** Pending summary commit

## Files Created/Modified

- `.gitignore` - Ignores repo-local secrets, virtualenv state, and runtime database/JSON artifacts.
- `compose/docker-compose.yml` - Adds explicit repo-root `.env` loading, keeps loopback-only ports, and removes duplicated LiteLLM secret mapping.
- `.env.example` - Extends the env contract with `CONTROL_PLANE_HOST` to match the control-plane command path.
- `config/litellm/config.yaml` - Keeps upstream URLs and keys sourced from `os.environ/...`.
- `config/prometheus/prometheus.yml` - Defines internal LiteLLM and control-plane scrape targets with explicit metrics paths.
- `config/grafana/provisioning/datasources/prometheus.yml` - Pins Grafana to the internal Prometheus service with a stable datasource UID.
- `config/grafana/provisioning/dashboards/dashboards.yml` - Sets the committed dashboard path and provider refresh metadata.
- `README.md` - Documents `.env` copy/chmod flow, bans shell-startup API key exports, and restates loopback-only defaults.

## Decisions Made

- Kept `env_file` loading explicit in Compose instead of relying on ambient shell exports or undocumented local setup.
- Used optional `env_file` loading so `docker compose -f compose/docker-compose.yml config` still works on a clean checkout before `.env` exists.
- Treated README secret-handling guidance as part of the security baseline, not as optional operator knowledge.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Made repo-root `.env` loading optional during static Compose validation**
- **Found during:** Task 1 (Lock every host-exposed service to loopback and wire env-file loading)
- **Issue:** Adding `env_file: ../.env` caused `docker compose -f compose/docker-compose.yml config` to fail on a clean checkout before the operator created `.env`.
- **Fix:** Switched Compose to long-form `env_file` entries with `required: false` so config rendering still works before first-run local setup.
- **Files modified:** `compose/docker-compose.yml`
- **Verification:** `docker compose -f compose/docker-compose.yml config` passed without a repo-local `.env`.
- **Committed in:** `f05b32f`

---

**Total deviations:** 1 auto-fixed (1 blocking)
**Impact on plan:** The fix preserved the explicit `.env` contract while keeping clean-checkout verification intact. No scope creep.

## Issues Encountered

- `docker compose -f compose/docker-compose.yml config` initially failed after introducing `env_file` because `.env` is intentionally operator-local. Making the entry optional resolved that without weakening the runtime contract.

## User Setup Required

Copy `.env.example` to `.env`, run `chmod 600 .env`, and populate the RAM, MGR, LiteLLM, and Grafana credentials before bringing the stack up.

## Next Phase Readiness

- The stack now has an explicit repo-root `.env` contract and loopback-only bindings for all operator-facing services.
- LiteLLM, Prometheus, and Grafana provisioning paths are stable and ready for the bootstrap and health-check work in `01-03`.
- No blockers identified for the next plan.

## Self-Check: PASSED

- Verified `.planning/phases/01-local-stack-foundation/01-02-SUMMARY.md` exists on disk.
- Verified task commits `f05b32f`, `a3c465d`, and `2d48538` exist in git history.
- Verified no stub-marker matches were present in the files modified by this plan.
