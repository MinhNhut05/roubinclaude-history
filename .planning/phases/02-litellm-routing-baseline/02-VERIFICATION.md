---
phase: 02-litellm-routing-baseline
verified: 2026-04-15T04:22:48Z
status: human_needed
score: "1/3 must-haves verified"
overrides_applied: 0
deferred:
  - truth: "Retry exhaustion triggers session fallback handling"
    addressed_in: "Phase 4"
    evidence: "Phase 4 goal is 'Allow a whole active session to cut over into Claude Pro automatically after retry exhaustion or manually by operator action,' and plan 04-01 is 'Implement retry-exhaustion detection and automatic session failover flow.'"
human_verification:
  - test: "With real credentials in .env and the local stack running, execute bash scripts/routecheck.sh"
    expected: "The script prints PASS lines for claude-opus-4-6, claude-sonnet-4-6, and claude-haiku-4-5 against the local LiteLLM proxy"
    why_human: "This depends on a live LiteLLM proxy, reachable upstreams, and real operator credentials"
  - test: "Run rclaude doctor followed by rclaude or rclaude launch on the operator machine"
    expected: "rclaude reports the loopback LiteLLM base URL and pinned aliases, then Claude Code starts using the local proxy defaults"
    why_human: "The final target is an interactive external claude CLI session, which cannot be safely completed in this workspace"
  - test: "Trigger a retriable proxy or upstream failure and inspect retry behavior"
    expected: "Transient failures consume up to 6 attempts and follow the committed exponential schedule before retry exhaustion"
    why_human: "The tests verify the committed contract and config alignment, but the phase does not expose a direct LiteLLM timing hook"
---

# Phase 2: LiteLLM Routing Baseline Verification Report

**Phase Goal:** Deliver a working gateway path from Claude Code into LiteLLM using the confirmed default tier mapping plus retry/backoff policy.
**Verified:** 2026-04-15T04:22:48Z
**Status:** human_needed
**Re-verification:** No - initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
| --- | --- | --- | --- |
| 1 | `rclaude` can launch a Claude Code session that targets the local LiteLLM base URL successfully. | ? UNCERTAIN | `src/rclaude/config.py:62-94` loads `.env` and `config/routing.yaml`, `src/rclaude/cli.py:34-49` builds the launch env and `execve`s `claude`, `tests/test_rclaude_cli.py:42-80` passed, and a direct CliRunner launch simulation captured `/usr/bin/claude` with `ANTHROPIC_BASE_URL=http://127.0.0.1:4000` plus the three pinned aliases. Final proof still depends on `.planning/phases/02-litellm-routing-baseline/02-HUMAN-UAT.md:3-15`. |
| 2 | The default v1 mapping routes Opus to RAM and Sonnet/Haiku to MGR as agreed. | ✓ VERIFIED | `config/routing.yaml:1-16` defines the mapping, `config/litellm/config.yaml:16-31` exposes matching LiteLLM aliases and upstream IDs, `tests/test_route_contract.py:34-51` passed, and `README.md:31-53` documents the same contract. |
| 3 | Failed API requests are retried up to 6 times with exponential backoff before escalation. | ? UNCERTAIN | `config/routing.yaml:18-23` defines the six-attempt exponential contract, `src/shared/retry_policy.py:6-12` mirrors it in importable Python constants, `config/litellm/config.yaml:2-14` wires the retry counts and retriable error classes, and `tests/test_retry_policy.py:4-9` plus `tests/test_retry_policy_integration.py:72-94` passed. `tests/test_retry_policy_integration.py:1` explicitly records that live LiteLLM timing still requires operator confirmation. |

**Score:** 1/3 truths verified

### Deferred Items

Items not yet met but explicitly addressed in later milestone phases.

| # | Item | Addressed In | Evidence |
| --- | --- | --- | --- |
| 1 | Retry exhaustion triggers session fallback handling | Phase 4 | `ROADMAP.md` Phase 4 goal explicitly covers automatic cutover after retry exhaustion, and Phase 4 plan `04-01` is reserved for retry-exhaustion detection and automatic session failover flow. |

### Required Artifacts

| Artifact | Expected | Status | Details |
| --- | --- | --- | --- |
| `config/routing.yaml` | Source-of-truth alias and retry contract | ✓ VERIFIED | 23 substantive lines defining `default_routes` and `retry_policy`; consumed by `src/rclaude/config.py` and both contract tests. |
| `config/litellm/config.yaml` | LiteLLM alias and retry configuration | ✓ VERIFIED | 34 substantive lines with three public aliases, upstream model IDs, retry counts, and retry error-class policy. |
| `src/shared/retry_policy.py` | Shared retry schedule and helper logic | ✓ VERIFIED | `MAX_ATTEMPTS`, `BACKOFF_SECONDS`, and `get_backoff_schedule()` exist and were imported successfully during spot-checks. |
| `src/rclaude/config.py` | Wrapper config loader for `.env` and route aliases | ✓ VERIFIED | Substantive parser and env builder at lines `62-175`; feeds `LaunchConfig` into the CLI. |
| `src/rclaude/cli.py` | Typer `doctor` and `launch` commands | ✓ VERIFIED | `doctor` and `launch` are implemented at lines `22-49`; launch simulation confirmed `os.execve()` receives the loopback base URL and pinned aliases. |
| `scripts/routecheck.sh` | Real inference probe for all three default aliases | ✓ VERIFIED | 133-line bash script with credential loading, POST probes to `/v1/chat/completions`, response validation, and fixed PASS lines; `bash -n` passed. |
| `tests/test_route_contract.py` | Contract verification for default mapping | ✓ VERIFIED | Parses `config/routing.yaml` and asserts the exact Opus/Sonnet/Haiku mapping; passed in the phase test run. |
| `tests/test_retry_policy.py` | Fast retry-schedule verification | ✓ VERIFIED | Imports the shared retry helper and asserts `[1, 2, 4, 8, 16, 32]`; passed in the phase test run. |
| `tests/test_retry_policy_integration.py` | Config-facing retry verification | ✓ VERIFIED | Parses `config/routing.yaml` and `config/litellm/config.yaml`, checks retry settings against the shared constants, and records the need for manual LiteLLM timing confirmation. |
| `tests/test_rclaude_cli.py` | Automated wrapper verification | ✓ VERIFIED | Passed; covers `load_launch_config()`, proxy env assembly, and redacted `doctor` output. |
| `.planning/phases/02-litellm-routing-baseline/02-HUMAN-UAT.md` | Manual startup verification path | ✓ VERIFIED | 8-step checklist covering bootstrap, route probe, `rclaude doctor`, `rclaude launch`, and proxy-default confirmation. |
| `README.md` | Operator-facing routing and wrapper docs | ✓ VERIFIED | Documents the routing baseline, retry contract, `rclaude doctor`, `rclaude launch`, and `routecheck.sh`. |

### Key Link Verification

| From | To | Via | Status | Details |
| --- | --- | --- | --- | --- |
| `config/routing.yaml` | `config/litellm/config.yaml` | route alias and upstream-model definitions | WIRED | The Opus/Sonnet/Haiku public aliases and upstream IDs match between the committed routing contract and LiteLLM config. |
| `tests/test_route_contract.py` | `config/routing.yaml` | parsing and asserting exact default mapping | WIRED | The test parses `config/routing.yaml` directly and asserts all three aliases, upstreams, upstream models, and notes strings. |
| `README.md` | `config/routing.yaml` | documented default route table | WIRED | The routing baseline table and wrapper docs repeat the same alias and upstream mapping defined in the contract file. |
| `config/routing.yaml` | `src/shared/retry_policy.py` | retry contract values mirrored in code | WIRED | `max_attempts: 6`, `initial_delay_seconds: 1`, and `max_delay_seconds: 32` match `MAX_ATTEMPTS` and `BACKOFF_SECONDS`. |
| `src/shared/retry_policy.py` | `tests/test_retry_policy.py` | imported backoff constants and schedule helper | WIRED | The unit test imports and asserts the shared constants and helper output directly. |
| `config/litellm/config.yaml` | `tests/test_retry_policy_integration.py` | proxy retry configuration asserted against the committed retry contract | WIRED | The integration test parses the committed LiteLLM config and compares it to the shared retry contract. |
| `src/rclaude/config.py` | `config/routing.yaml` | default model aliases loaded from the committed route contract | WIRED | `load_launch_config()` calls `load_default_routes()` and copies the `public_model` fields into `LaunchConfig`. |
| `src/rclaude/cli.py` | `config/routing.yaml` | exported `ANTHROPIC_DEFAULT_*_MODEL` env values | WIRED | `launch_config.build_launch_env()` sets `ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL`, and `ANTHROPIC_DEFAULT_HAIKU_MODEL` before `execve()`. |
| `scripts/routecheck.sh` | `config/litellm/config.yaml` | real requests sent through the three default route aliases | WIRED | The script probes the same three aliases exposed in LiteLLM config and validates that the responses contain `choices`. |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
| --- | --- | --- | --- | --- |
| `src/rclaude/cli.py` | `launch_config`, `launch_env` | `load_launch_config()` in `src/rclaude/config.py`, which reads `.env` and `config/routing.yaml` | Yes - launch simulation captured the effective base URL and all three alias env vars | ✓ FLOWING |
| `tests/test_retry_policy_integration.py` | `routing_retry_policy`, `litellm_settings`, `router_settings`, `proxy_retry_policy` | direct parsing of `config/routing.yaml` and `config/litellm/config.yaml` | Yes - the data comes from committed config, not hardcoded empty values | ✓ FLOWING |
| `scripts/routecheck.sh` | `LITELLM_PORT`, `LITELLM_MASTER_KEY`, `response` | repo-local `.env` plus live POSTs to LiteLLM `/v1/chat/completions` | Requires a running proxy and real credentials | ? HUMAN NEEDED |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
| --- | --- | --- | --- |
| Phase 2 automated verification suite | `PYTHONPATH=src ./.venv/bin/pytest tests/test_route_contract.py tests/test_retry_policy.py tests/test_retry_policy_integration.py tests/test_rclaude_cli.py -q` | `5 passed in 0.02s` | ✓ PASS |
| Shared retry schedule exports the committed contract | `./.venv/bin/python -c "from src.shared.retry_policy import get_backoff_schedule; print(list(get_backoff_schedule()))"` | `[1, 2, 4, 8, 16, 32]` | ✓ PASS |
| Wrapper launch path passes the loopback base URL and pinned aliases into `execve()` | `./.venv/bin/python - <<'PY'  # CliRunner launch simulation` | Captured `path=/usr/bin/claude`, `argv=['/usr/bin/claude', '--print']`, `base_url=http://127.0.0.1:4000`, and the three alias env vars | ✓ PASS |
| Route probe script is runnable bash | `bash -n scripts/routecheck.sh` | `ROUTECHECK_OK` | ✓ PASS |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
| --- | --- | --- | --- | --- |
| `ROUTE-01` | `02-03` | Operator can start a new Claude Code session with `rclaude` and have the configured default tier mapping applied automatically. | ? NEEDS HUMAN | `src/rclaude/config.py:62-94` and `src/rclaude/cli.py:34-49` assemble the launch env from committed config, `tests/test_rclaude_cli.py:42-80` passed, and the launch simulation confirmed the proxy base URL and aliases. Final proof is still the committed human UAT. |
| `ROUTE-03` | `02-02` | API-backed sessions retry failed requests up to 6 times with exponential backoff before the session is marked for fallback. | ? NEEDS HUMAN | The retry contract is fully implemented in `config/routing.yaml`, `src/shared/retry_policy.py`, and `config/litellm/config.yaml`, and both retry tests passed. Live retry timing still needs operator confirmation, while the later session-fallback behavior is explicitly deferred to Phase 4. |
| `ROUTE-04` | `02-01`, `02-03` | The default v1 mapping uses the tested routes `opus -> RAM claude-opus-4.6`, `sonnet -> MGR cx/gpt-5.4`, and `haiku -> MGR cx/gpt-5.1-codex-mini-high`. | ✓ SATISFIED | The mapping is consistent across `config/routing.yaml:1-16`, `config/litellm/config.yaml:16-31`, `tests/test_route_contract.py:34-51`, and `README.md:31-53`. |

No orphaned Phase 2 requirements were found. PLAN frontmatter claims `ROUTE-01`, `ROUTE-03`, and `ROUTE-04`, and `REQUIREMENTS.md` maps the same three IDs to Phase 2.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
| --- | --- | --- | --- | --- |
| None | - | No blocker or warning stub patterns found in the scanned phase artifacts | Info | The scan found no TODO/FIXME/placeholder markers and no empty user-visible implementations in the phase-owned files. |

### Human Verification Required

### 1. Real Alias Probe

**Test:** With real credentials in `.env` and the local stack running, execute `bash scripts/routecheck.sh`.
**Expected:** The script returns exactly `PASS claude-opus-4-6 -> ram`, `PASS claude-sonnet-4-6 -> mgr`, and `PASS claude-haiku-4-5 -> mgr`.
**Why human:** This depends on a live LiteLLM proxy, reachable upstreams, and real operator credentials.

### 2. Interactive `rclaude` Launch

**Test:** Follow `.planning/phases/02-litellm-routing-baseline/02-HUMAN-UAT.md`, especially `rclaude doctor` followed by `rclaude` or `rclaude launch`.
**Expected:** `rclaude doctor` reports the loopback LiteLLM base URL and pinned aliases, and Claude Code starts on the operator machine using the local proxy defaults.
**Why human:** The final target is an interactive external CLI session; this workspace can verify env assembly, not a real Claude Code startup.

### 3. Live Retry Timing

**Test:** Trigger a retriable upstream or proxy failure and inspect the proxy behavior or logs during the failed request.
**Expected:** Only transient failures retry, retries stop after 6 attempts, and the wait pattern matches the committed exponential schedule rather than retrying non-transient auth/bad-request/policy errors.
**Why human:** `tests/test_retry_policy_integration.py` explicitly notes that Phase 2 does not expose a direct LiteLLM timing hook, so the live backoff behavior cannot be proven from committed tests alone.

### Gaps Summary

No implementation gaps were found in the Phase 2 code or committed verification artifacts. Status remains `human_needed` because the live route probe, the interactive Claude Code launch, and the runtime retry/backoff behavior all require operator confirmation against a running local stack. The later session-fallback action after retry exhaustion is scheduled for Phase 4 and is recorded above as deferred rather than treated as a Phase 2 failure.

---

_Verified: 2026-04-15T04:22:48Z_
_Verifier: Claude (gsd-verifier)_
