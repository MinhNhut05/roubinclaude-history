# Requirements: RoubinClaude

**Defined:** 2026-04-14
**Core Value:** Starting a Claude Code session should reliably land on the right backend, stay stable for the full session, and remain operator-controllable when the API pool stops being trustworthy.

## v1 Requirements

### Session Routing

- [x] **ROUTE-01**: Operator can start a new Claude Code session with `rclaude` and have the configured default tier mapping applied automatically.
- [ ] **ROUTE-02**: Each `rclaude` session stays pinned to one selected route/profile for its lifetime unless an explicit session failover occurs.
- [x] **ROUTE-03**: API-backed sessions retry failed requests up to 6 times with exponential backoff before the session is marked for fallback.
- [x] **ROUTE-04**: The default v1 mapping uses the tested routes `opus -> RAM claude-opus-4.6`, `sonnet -> MGR cx/gpt-5.4`, and `haiku -> MGR cx/gpt-5.1-codex-mini-high`.

### Profile Management

- [ ] **PROF-01**: Operator can define separate API-billing and Claude Pro launch profiles using isolated Claude Code config roots.
- [ ] **PROF-02**: When API routing exhausts its retry budget, the active session can switch as a whole to a selected Claude Pro profile.
- [ ] **PROF-03**: Operator can manually switch an active session to a Claude Pro profile from the local dashboard.
- [ ] **PROF-04**: A Claude Pro-targeted session launches without stale API credentials leaking into its environment.

### Control Plane

- [ ] **CTRL-01**: Operator can view active and recent sessions with current route, profile, retry state, and fallback status.
- [ ] **CTRL-02**: Operator can change the default route/profile used for future sessions from the dashboard.
- [ ] **CTRL-03**: Operator can change retry count, exponential backoff parameters, and route weights from the dashboard.
- [ ] **CTRL-04**: Operator can enable or disable individual upstreams (`RAM`, `MGR`) from the dashboard.
- [ ] **CTRL-05**: The control plane clearly separates actions for future-session defaults from actions that mutate an active session.

### Observability

- [ ] **OBS-01**: Operator can view request count, success rate, error rate, latency, token usage, and estimated spend by provider, model, and session in Grafana.
- [ ] **OBS-02**: Prometheus scrapes both LiteLLM and wrapper/control-plane metrics on localhost.
- [ ] **OBS-03**: Metrics and logs for each session share a stable session identifier so fallbacks can be explained after the fact.

### Security and Operations

- [x] **SEC-01**: Secrets are loaded from `.env` or equivalent runtime-managed files instead of shell startup files.
- [x] **SEC-02**: Dashboard, Grafana, and control services bind to localhost by default.
- [ ] **SEC-03**: The full stack can be recreated from versioned configuration and Docker Compose on the same machine.

## v2 Requirements

### Routing Automation

- **AUTO-01**: Operator can enable weighted routing across multiple healthy upstreams for tiers that truly support inference on more than one provider.
- **AUTO-02**: Operator can enable latency-based or cost-based automatic route changes once manual control and baseline observability are proven.

### Scope Expansion

- **SCOPE-01**: Operator can expose the control plane beyond localhost with explicit access control.
- **SCOPE-02**: Multiple operators or machines can share one coordinated routing control plane.

## Out of Scope

| Feature | Reason |
|---------|--------|
| Request-level Claude Pro balancing | Conflicts with the agreed session-level fallback model |
| Latency-triggered automatic failover in v1 | User explicitly wants latency observed but not used as an automatic trigger |
| Full real weighted round robin for Opus on day one | Current MGR Opus inference behavior is not reliable enough |
| Remote multi-user dashboard for v1 | Adds auth and networking scope that does not serve the local-only goal |
| Shell-managed secret rotation | Unsafe and too easy to drift compared with env-based runtime config |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| ROUTE-01 | Phase 2 | Complete |
| ROUTE-02 | Phase 3 | Pending |
| ROUTE-03 | Phase 2 | Complete |
| ROUTE-04 | Phase 2 | Complete |
| PROF-01 | Phase 3 | Pending |
| PROF-02 | Phase 4 | Pending |
| PROF-03 | Phase 4 | Pending |
| PROF-04 | Phase 3 | Pending |
| CTRL-01 | Phase 4 | Pending |
| CTRL-02 | Phase 5 | Pending |
| CTRL-03 | Phase 5 | Pending |
| CTRL-04 | Phase 5 | Pending |
| CTRL-05 | Phase 5 | Pending |
| OBS-01 | Phase 6 | Pending |
| OBS-02 | Phase 6 | Pending |
| OBS-03 | Phase 6 | Pending |
| SEC-01 | Phase 1 | Complete |
| SEC-02 | Phase 1 | Complete |
| SEC-03 | Phase 1 | Human verification pending |

**Coverage:**
- v1 requirements: 19 total
- Mapped to phases: 19
- Unmapped: 0

---
*Requirements defined: 2026-04-14*
*Last updated: 2026-04-14 after Phase 1 completion*
