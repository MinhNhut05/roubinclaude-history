# Project Research Summary

**Project:** RoubinClaude
**Domain:** Local Claude Code routing gateway and control plane
**Researched:** 2026-04-14
**Confidence:** MEDIUM

## Executive Summary

RoubinClaude is best treated as two tightly-coupled layers: a wrapper-owned session/control layer and a LiteLLM-owned gateway layer. Official LiteLLM docs support the gateway part well: a local OpenAI-compatible proxy, retries/fallback primitives, Docker deployment, and admin/usage visibility. Official Claude Code docs add two critical behaviors: if `ANTHROPIC_API_KEY` is present, it overrides subscription auth, and `CLAUDE_CONFIG_DIR` allows multiple config roots side by side. Together, those details point to profile-based launches rather than ad hoc shell exports.

The recommended v1 architecture is therefore a local `rclaude` launcher plus a small localhost control-plane service that owns session ids, auth profiles, and fallback decisions, while LiteLLM owns upstream routing to RAM and MGR. Named profiles should map to distinct `CLAUDE_CONFIG_DIR` roots so API-backed and Claude Pro sessions do not trample each other's credentials. Prometheus and Grafana should be provisioned as code alongside the gateway stack. The main risk is not routing throughput; it is auth/profile correctness and the boundary between "future defaults" and "active session state."

## Key Findings

### Recommended Stack

The strongest fit is a Docker Compose stack for LiteLLM, Prometheus, and Grafana, backed by a Python wrapper/control plane for `rclaude`, session state, and localhost control actions. This combination matches the user's local-only and reinstallable requirements while avoiding shell-driven drift.

**Core technologies:**
- **LiteLLM Proxy:** local gateway, route abstraction, retries, and spend-oriented observability
- **Python + FastAPI:** wrapper and control-plane runtime for launch orchestration and dashboard actions
- **SQLite:** durable local session/default state
- **Prometheus + Grafana:** metrics storage and operator dashboards
- **Docker Compose:** reproducible local deployment

### Expected Features

The non-negotiable launch features are a single `rclaude` entrypoint, sticky per-session routing, retry plus exponential backoff, named auth profiles, session-level cutover to Claude Pro, operator controls for defaults/toggles, and full local observability. The most valuable differentiator is not generic load balancing; it is safe session-wide switching between API billing and Claude Pro.

**Must have (table stakes):**
- Sticky session routing through `rclaude`
- Confirmed tier mapping with retry/backoff
- Local dashboard and metrics visibility
- Reproducible Docker-based install

**Should have (competitive):**
- Session-level Claude Pro fallback
- Wrapper-managed auth profiles
- Active-session cutover controls

**Defer (v2+):**
- Real multi-upstream weighted balancing where inference support is not yet proven
- Latency- or cost-driven automatic routing
- Multi-user remote administration

### Architecture Approach

The wrapper should own session ids, auth profile resolution, and session failover. LiteLLM should remain the request gateway that normalizes access to RAM and MGR. Prometheus and Grafana should observe both the wrapper and the gateway, tied together by shared session identifiers so operational explanations stay readable.

**Major components:**
1. **`rclaude` launcher** -- starts Claude Code with the intended session env and profile
2. **Local control API** -- stores defaults, active-session state, and operator mutations
3. **LiteLLM proxy** -- routes model traffic to RAM/MGR
4. **Observability stack** -- Prometheus scrape plus Grafana dashboards

### Critical Pitfalls

1. **API env overrides Claude Pro** -- sanitize env completely for Pro-targeted launches
2. **Model list does not guarantee inference** -- only enable routes proven by real requests
3. **LiteLLM is not the session orchestrator** -- keep stickiness and failover in the wrapper layer
4. **Dashboard controls blur live vs future state** -- separate active-session actions from default policy edits
5. **Metrics lack session correlation** -- label wrapper and gateway telemetry with the same session id

## Implications for Roadmap

Based on research, suggested phase structure:

### Phase 1: Local Stack Foundation
**Rationale:** Secret handling, Dockerized services, and localhost safety must exist before routing work is trustworthy.
**Delivers:** Compose stack, env contract, local-only bindings
**Addresses:** installability and security foundations
**Avoids:** shell-secret drift and exposed admin surfaces

### Phase 2: API Routing Baseline
**Rationale:** The project needs a known-good API path and validated tier mapping before session abstractions are added.
**Delivers:** LiteLLM route config plus retry/backoff behavior
**Uses:** LiteLLM proxy and validated upstream routes
**Implements:** gateway component

### Phase 3: Session and Profile Orchestration
**Rationale:** Stickiness and auth profile abstraction are the real product logic.
**Delivers:** session store, profile model, wrapper-owned launch behavior
**Implements:** wrapper/control-plane boundary

### Phase 4: Claude Pro Failover
**Rationale:** Automatic and manual cutover depend on the session/profile foundation.
**Delivers:** retry-exhaustion fallback and operator-triggered session switching

### Phase 5: Control Plane UX
**Rationale:** Once session logic exists, defaults and operator mutations can be exposed safely.
**Delivers:** dashboard actions for defaults, weights, retries, and upstream toggles

### Phase 6: Full Observability
**Rationale:** Metrics are most useful once the core behaviors exist and can be explained end-to-end.
**Delivers:** Prometheus scrape config, Grafana dashboards, session-correlated telemetry

### Phase Ordering Rationale

- Routing comes before failover because failover is meaningless without a stable baseline route.
- Session/profile orchestration comes before dashboard controls because the UI needs durable, well-defined state to mutate.
- Observability lands last in roadmap order, but metric hooks should start earlier so final dashboards are not stitched together from missing data.

### Research Flags

Phases likely needing deeper research during planning:
- **Phase 3:** Claude Code auth/profile isolation details need implementation-level validation.
- **Phase 4:** Active-session cutover semantics may require experimentation with how `claude` sessions can be relaunched or redirected.
- **Phase 6:** Exact metric coverage between LiteLLM and wrapper telemetry should be validated against real request flows.

Phases with standard patterns (skip research-phase):
- **Phase 1:** Docker Compose, localhost binding, and env-file hygiene are established patterns.
- **Phase 2:** LiteLLM route config and retry/backoff setup follow documented gateway patterns.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | Core gateway and observability choices are directly supported by official docs |
| Features | MEDIUM | User intent is clear, but some operator UX details will solidify during implementation |
| Architecture | MEDIUM | Wrapper-versus-gateway split is strong, but Pro cutover details still need validation |
| Pitfalls | HIGH | Biggest risks are already visible from official auth docs and the upstream probe results |

**Overall confidence:** MEDIUM

### Gaps to Address

- Exact wrapper UX for managing multiple `CLAUDE_CONFIG_DIR`-backed Claude Code profiles locally without unsafe global mutation
- Whether active-session cutover can be performed in-process or should be modeled as controlled session relaunch
- Which LiteLLM config and reload path best support dashboard-edited defaults while keeping active sessions stable

## Sources

### Primary (HIGH confidence)
- https://docs.litellm.ai/ -- proxy mode, Docker deployment, routing/retry concepts
- https://github.com/BerriAI/litellm/releases -- stable version line
- https://code.claude.com/docs/en/settings -- Claude Code settings hierarchy
- https://code.claude.com/docs/en/env-vars -- API key and base URL environment behavior
- https://docs.docker.com/reference/compose-file/volumes/ -- Compose persistence model
- https://prometheus.io/docs/prometheus/2.53/configuration/configuration/ -- scrape config model
- https://grafana.com/tutorials/provision-dashboards-and-data-sources/ -- provisioning as code

### Secondary (MEDIUM confidence)
- Project brief and probe notes from 2026-04-14 -- confirmed RAM/MGR model behavior and current routing constraints

---
*Research completed: 2026-04-14*
*Ready for roadmap: yes*
