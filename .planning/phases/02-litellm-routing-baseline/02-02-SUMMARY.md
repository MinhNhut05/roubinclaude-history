---
phase: 02-litellm-routing-baseline
plan: "02"
subsystem: infra
tags: [litellm, retry, routing, pytest]
requires:
  - phase: 01-local-stack-foundation
    provides: Docker Compose scaffold, initial LiteLLM config mount, and Python test workspace
  - phase: 02-litellm-routing-baseline/01
    provides: Versioned default route mapping in config/routing.yaml and LiteLLM model aliases
provides:
  - Shared six-attempt exponential retry contract in versioned config and Python constants
  - LiteLLM retry settings that retry only transient failure classes
  - Deterministic unit and config-facing tests for ROUTE-03 drift detection
affects: [02-03, failover-control, wrapper-launch, routing-baseline]
tech-stack:
  added: []
  patterns:
    - Shared retry contract mirrored between routing config, LiteLLM config, and tests
    - Config-facing verification via committed file parsing instead of comment-only documentation
key-files:
  created:
    - src/shared/retry_policy.py
    - tests/test_retry_policy.py
    - tests/test_retry_policy_integration.py
  modified:
    - config/routing.yaml
    - config/litellm/config.yaml
    - README.md
    - tests/test_route_contract.py
key-decisions:
  - Keep config/routing.yaml as the versioned retry contract and mirror its exact values into importable Python constants.
  - Exclude authentication, bad request, and policy failures from proxy retries by setting their LiteLLM retry counts to zero.
  - Parse committed config files directly in tests instead of adding a YAML dependency just for retry-contract verification.
patterns-established:
  - "Retry contract pattern: routing.yaml defines the public contract, shared.retry_policy exposes importable constants, and tests assert config drift."
  - "Transient-only retries: only InternalServerError, RateLimitError, and TimeoutError consume the six-attempt retry budget."
requirements-completed: [ROUTE-03]
duration: 5min
completed: 2026-04-14
---

# Phase 2 Plan 2: Retry Contract Summary

**Six-attempt exponential retry policy wired into routing config, LiteLLM proxy settings, and committed drift-detection tests**

## Performance

- **Duration:** 5 min
- **Started:** 2026-04-14T15:01:00Z
- **Completed:** 2026-04-14T15:05:58Z
- **Tasks:** 3
- **Files modified:** 7

## Accomplishments

- Added one shared retry contract with `MAX_ATTEMPTS = 6` and `BACKOFF_SECONDS = (1, 2, 4, 8, 16, 32)`.
- Mirrored the same retry budget into LiteLLM config and explicitly disabled retries for auth, bad-request, and content-policy failures.
- Added deterministic unit and config-facing tests so drift between docs, config, and Python constants fails fast.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add one shared retry contract with the exact six-attempt exponential schedule** - `7c33014` (`feat`)
2. **Task 2: Wire the retry contract into LiteLLM config with retriable error classes only** - `318e8d3` (`feat`)
3. **Task 3: Add a config-facing verification for the committed retry contract** - `fdeaa1d` (`test`)

## Files Created/Modified

- `config/routing.yaml` - Added the versioned `retry_policy` block for the six-attempt exponential contract.
- `src/shared/retry_policy.py` - Exposes the shared retry constants and ordered schedule helper.
- `tests/test_retry_policy.py` - Verifies the retry schedule, attempt count, and max delay cap.
- `config/litellm/config.yaml` - Mirrors the retry budget into LiteLLM and router retry settings, including transient-only retry classes.
- `README.md` - Documents the API-backed retry contract in the routing baseline section.
- `tests/test_retry_policy_integration.py` - Parses committed config files and asserts exact alignment with the shared retry constants.
- `tests/test_route_contract.py` - Ignores non-route top-level config blocks so route mapping assertions remain stable.

## Decisions Made

- Kept the retry values explicit in both `config/routing.yaml` and `shared.retry_policy` so later phases can import or assert the same contract without magic numbers.
- Treated only transient transport/server failures as retriable in LiteLLM because retrying auth, bad-request, or policy failures would violate the threat model for `ROUTE-03`.
- Used direct config parsing in tests instead of adding a new YAML dependency, which keeps the verification path lightweight and committed.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed the existing route-contract parser to tolerate the new retry policy block**
- **Found during:** Task 1 (Add one shared retry contract with the exact six-attempt exponential schedule)
- **Issue:** `tests/test_route_contract.py` treated every top-level key in `config/routing.yaml` as a default route, so adding `retry_policy:` would have broken the already-committed route mapping test.
- **Fix:** Scoped the parser to the `default_routes` section only.
- **Files modified:** `tests/test_route_contract.py`
- **Verification:** `PYTHONPATH=src ./.venv/bin/pytest tests/test_retry_policy.py tests/test_route_contract.py -q`
- **Committed in:** `7c33014`

**2. [Rule 3 - Blocking] Used the repo-local virtualenv for verification because `uv` was unavailable on PATH**
- **Found during:** Task 1 verification
- **Issue:** The plan’s `uv run pytest ...` commands could not run in this workspace because `uv` was not installed on PATH, and the system Python lacked `pytest`.
- **Fix:** Switched verification to `PYTHONPATH=src ./.venv/bin/pytest ...`, which uses the repo’s existing virtualenv.
- **Files modified:** None
- **Verification:** All plan tests passed via `PYTHONPATH=src ./.venv/bin/pytest tests/test_route_contract.py tests/test_retry_policy.py tests/test_retry_policy_integration.py -q`
- **Committed in:** Not applicable (environment-only fallback)

---

**Total deviations:** 2 auto-fixed (1 bug, 1 blocking)
**Impact on plan:** Both deviations were required to keep the contract tests runnable and accurate. No scope creep.

## Issues Encountered

- The workspace did not expose `uv` on PATH even though the repo expects it. Verification still completed successfully using the checked-in `.venv`.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Later phases can now rely on one committed retry exhaustion boundary across routing config, proxy config, and tests.
- Live proxy backoff timing is still a manual confirmation item because this phase does not expose a direct LiteLLM timing hook.

## Self-Check: PASSED

- Verified the summary file and all created retry-policy artifacts exist.
- Verified task commits `7c33014`, `318e8d3`, and `fdeaa1d` exist in git history.

---
*Phase: 02-litellm-routing-baseline*
*Completed: 2026-04-14*
