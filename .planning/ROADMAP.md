# Roadmap: RoubinClaude

## Overview

This roadmap builds the product in dependency order: first a reproducible localhost stack, then a known-good LiteLLM gateway path, then wrapper-owned session/profile orchestration, then Claude Pro failover controls, and finally the operator-facing dashboard and observability surfaces. The key principle throughout is that session behavior belongs to the wrapper, while upstream request routing belongs to LiteLLM.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Local Stack Foundation** - Create the reproducible localhost stack, env contract, and safe local defaults.
- [x] **Phase 2: LiteLLM Routing Baseline** - Stand up the gateway with the confirmed default tier mapping and retry policy. (completed 2026-04-15)
- [ ] **Phase 3: Session and Profile Core** - Add sticky session state and profile-based Claude launch isolation.
- [ ] **Phase 4: Claude Pro Session Failover** - Support automatic and manual cutover of whole sessions into Claude Pro.
- [ ] **Phase 5: Control Plane UX** - Expose safe dashboard controls for defaults, weights, and upstream toggles.
- [ ] **Phase 6: Observability and Operations** - Complete Prometheus and Grafana visibility with session-correlated telemetry.

## Phase Details

### Phase 1: Local Stack Foundation
**Goal**: Build the local Docker Compose stack, env layout, and localhost-only defaults that every later phase depends on.
**Depends on**: Nothing (first phase)
**Requirements**: SEC-01, SEC-02, SEC-03
**Success Criteria** (what must be TRUE):
  1. Operator can bootstrap the local stack from versioned configuration and bring services up successfully on the same machine.
  2. Secrets are read from env-managed files instead of shell startup files.
  3. Dashboard and control services listen on localhost by default.
**Plans**: 3 plans

Plans:
- [x] 01-01: Scaffold repository structure, Compose files, and env examples.
- [x] 01-02: Configure localhost-only bindings, volumes, and secret-loading conventions.
- [x] 01-03: Add bootstrap and health-check flow for clean reinstall verification.

### Phase 2: LiteLLM Routing Baseline
**Goal**: Deliver a working gateway path from Claude Code into LiteLLM using the confirmed default tier mapping plus retry/backoff policy.
**Depends on**: Phase 1
**Requirements**: ROUTE-01, ROUTE-03, ROUTE-04
**Success Criteria** (what must be TRUE):
  1. `rclaude` can launch a Claude Code session that targets the local LiteLLM base URL successfully.
  2. The default v1 mapping routes Opus to RAM and Sonnet/Haiku to MGR as agreed.
  3. Failed API requests are retried up to 6 times with exponential backoff before escalation.
**Plans**: 3 plans

Plans:
- [x] 02-01: Define LiteLLM model aliases and upstream config for the tested route set.
- [x] 02-02: Implement and verify retry/backoff behavior for API-backed routes.
- [x] 02-03: Connect the wrapper launch path to the local proxy and validate end-to-end session startup.

### Phase 3: Session and Profile Core
**Goal**: Make sessions sticky and introduce named launch profiles with isolated Claude Code config roots.
**Depends on**: Phase 2
**Requirements**: ROUTE-02, PROF-01, PROF-04
**Success Criteria** (what must be TRUE):
  1. Each `rclaude` launch creates a stable session record with pinned route/profile state.
  2. API-billing and Claude Pro launches use separate profile definitions and isolated Claude Code config roots.
  3. Claude Pro-targeted launches do not inherit stale API credentials.
**Plans**: 3 plans

Plans:
- [ ] 03-01: Implement the session store and session identifier lifecycle.
- [ ] 03-02: Model named profiles and map them to isolated `CLAUDE_CONFIG_DIR` roots.
- [ ] 03-03: Build sanitized process launch logic for API and Claude Pro profiles.

### Phase 4: Claude Pro Session Failover
**Goal**: Allow a whole active session to cut over into Claude Pro automatically after retry exhaustion or manually by operator action.
**Depends on**: Phase 3
**Requirements**: PROF-02, PROF-03, CTRL-01
**Success Criteria** (what must be TRUE):
  1. A session that exhausts its retry budget can switch to a selected Claude Pro profile.
  2. Operator can see which active session is on which route/profile and whether fallback happened.
  3. Operator can manually trigger a cutover for an active session from the local control surface.
**Plans**: 3 plans

Plans:
- [ ] 04-01: Implement retry-exhaustion detection and automatic session failover flow.
- [ ] 04-02: Expose a control API for manual active-session cutover.
- [ ] 04-03: Surface active and recent session state for operator inspection.

### Phase 5: Control Plane UX
**Goal**: Expose safe configuration controls for future-session defaults and upstream policy without corrupting active session state.
**Depends on**: Phase 4
**Requirements**: CTRL-02, CTRL-03, CTRL-04, CTRL-05
**Success Criteria** (what must be TRUE):
  1. Operator can change the default route/profile used for future sessions from the dashboard.
  2. Operator can change retry count, exponential backoff settings, and route weights from the dashboard.
  3. Operator can enable or disable RAM and MGR individually from the dashboard.
  4. Active-session mutations and future-default edits are clearly separated in the UX and storage model.
**Plans**: 3 plans

Plans:
- [ ] 05-01: Implement persistent policy/default storage and validation rules.
- [ ] 05-02: Build dashboard actions for future-session defaults and tuning controls.
- [ ] 05-03: Add upstream toggle workflows and safety checks for operator changes.

### Phase 6: Observability and Operations
**Goal**: Deliver explainable metrics and dashboards that tie requests, retries, and fallbacks back to one session narrative.
**Depends on**: Phase 5
**Requirements**: OBS-01, OBS-02, OBS-03
**Success Criteria** (what must be TRUE):
  1. Prometheus scrapes both LiteLLM and wrapper/control-plane metrics successfully.
  2. Grafana shows request volume, success/error rate, latency, token usage, and spend by provider/model/session.
  3. Automatic and manual failover events can be explained through shared session identifiers across metrics and logs.
  4. Grafana datasources and dashboards are reprovisioned from versioned config on reinstall.
**Plans**: 3 plans

Plans:
- [ ] 06-01: Instrument wrapper and control-plane metrics with shared session labels.
- [ ] 06-02: Wire Prometheus scrape jobs and retention settings for the local stack.
- [ ] 06-03: Provision Grafana datasources and dashboards for routing, spend, and failover visibility.

## Progress

**Execution Order:**
Phases execute in numeric order: 1 -> 2 -> 3 -> 4 -> 5 -> 6

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Local Stack Foundation | 3/3 | Complete | 2026-04-14 |
| 2. LiteLLM Routing Baseline | 3/3 | Complete   | 2026-04-15 |
| 3. Session and Profile Core | 0/3 | Not started | - |
| 4. Claude Pro Session Failover | 0/3 | Not started | - |
| 5. Control Plane UX | 0/3 | Not started | - |
| 6. Observability and Operations | 0/3 | Not started | - |
