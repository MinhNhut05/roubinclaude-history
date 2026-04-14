# Feature Research

**Domain:** Local Claude Code routing gateway and control plane
**Researched:** 2026-04-14
**Confidence:** MEDIUM

## Feature Landscape

### Table Stakes (Users Expect These)

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Stable single entrypoint | The operator should not have to remember which alias or env combo maps to which backend | LOW | `rclaude` replaces scattered shell aliases. |
| Session stickiness | Claude Code sessions feel inconsistent if the backend moves mid-context without explicit cutover | MEDIUM | Sticky state must live outside LiteLLM. |
| Central retry/backoff policy | Multi-upstream routing is not credible without standardized recovery behavior | MEDIUM | Required for the agreed 6 retries with exponential backoff. |
| Provider health and route toggles | Operators expect to disable broken upstreams quickly | MEDIUM | Best exposed through a local control plane instead of shell edits. |
| Metrics by provider/model | Without visibility into errors, latency, and spend, routing decisions become guesswork | MEDIUM | Prometheus and Grafana cover this well. |
| Reproducible install | A local routing stack should be recreatable after machine changes or cleanup | LOW | Docker Compose and env files satisfy this expectation. |

### Differentiators (Competitive Advantage)

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Session-level Claude Pro fallback | Preserves continuity when API billing routes fail or become unsuitable | HIGH | Needs clean auth/profile isolation because API keys override subscription auth when present. |
| Wrapper-managed auth profiles | Lets the operator switch between API billing and Claude Pro identities deliberately | HIGH | This is the most technically sensitive part of the product. |
| Active-session cutover from dashboard | Gives immediate operator control without editing shell config or restarting the stack | HIGH | Requires a control API and durable session registry. |
| Adjustable route weights and defaults | Keeps room for future mixed-provider routing while honoring today's fixed mapping | MEDIUM | Initial values can still be 100/0 style fixed defaults. |

### Anti-Features (Commonly Requested, Often Problematic)

| Feature | Why Requested | Why Problematic | Alternative |
|---------|---------------|-----------------|-------------|
| Request-level Claude Pro load balancing | Sounds like "more capacity" | Breaks session coherence and mixes incompatible auth/routing semantics | Whole-session fallback only |
| Latency-based auto-failover in v1 | Seems smart and automatic | The operator explicitly does not want routing decisions driven by latency right now | Observe latency, do not act on it |
| Editing `.zshrc` / global settings for every route change | Fast to prototype | Creates drift, stale state, and unsafe secret handling | Central config plus dashboard actions |
| Remote multi-user admin surface | Feels extensible | Adds auth, networking, and hardening work that does not help the single-user local goal | Localhost-only control plane |

## Feature Dependencies

```text
Dashboard controls
    └──requires──> Durable session store
                       └──requires──> Session identifiers in wrapper

Claude Pro fallback
    └──requires──> Auth profile abstraction
                       └──requires──> Clean env isolation per launched session

Grafana dashboards
    └──requires──> Prometheus scrape targets
                       └──requires──> Metrics exposed by LiteLLM and wrapper
```

### Dependency Notes

- **Dashboard controls require durable session store:** active-session actions are impossible if the current route/profile only lives in process memory.
- **Claude Pro fallback requires auth profile abstraction:** wrapper logic must know how to launch Claude Code without leaking API env into a Pro-targeted session.
- **Grafana dashboards require Prometheus scrape targets:** observability cannot be an afterthought; instrumentation and labels need to exist early.

## MVP Definition

### Launch With (v1)

- [ ] Single `rclaude` entrypoint with sticky session routing -- essential for replacing the current alias sprawl
- [ ] Confirmed default tier mapping with 6 retries and exponential backoff -- core routing promise
- [ ] Named auth profiles and automatic/manual session cutover to Claude Pro -- required fallback behavior
- [ ] Local dashboard controls for defaults, weights, retry/backoff, and upstream toggles -- required operator control
- [ ] Prometheus plus Grafana metrics for requests, errors, latency, tokens, and spend -- required visibility
- [ ] Docker Compose install and env-based secret management -- required clean reinstallability

### Add After Validation (v1.x)

- [ ] Smarter weight presets per tier -- add once current fixed routing proves stable
- [ ] Optional session history and annotations in the dashboard -- useful once operational workflow settles

### Future Consideration (v2+)

- [ ] Real weighted balancing for tiers with multiple healthy upstreams -- only when upstream inference support is reliable
- [ ] Latency-aware or cost-aware automatic routing rules -- only if the operator later wants automation
- [ ] Multi-user or remote-host administration -- only if the tool grows beyond one machine

## Feature Prioritization Matrix

| Feature | User Value | Implementation Cost | Priority |
|---------|------------|---------------------|----------|
| Sticky `rclaude` session routing | HIGH | MEDIUM | P1 |
| Retry and exponential backoff | HIGH | MEDIUM | P1 |
| Claude Pro auth profiles and failover | HIGH | HIGH | P1 |
| Dashboard defaults and upstream toggles | HIGH | HIGH | P1 |
| Grafana metrics stack | HIGH | MEDIUM | P1 |
| Weight tuning controls | MEDIUM | MEDIUM | P2 |
| Session history niceties | MEDIUM | LOW | P2 |
| Multi-user remote control plane | LOW | HIGH | P3 |

**Priority key:**
- P1: Must have for launch
- P2: Should have, add when possible
- P3: Nice to have, future consideration

## Competitor Feature Analysis

| Feature | Native Claude Code config | Raw shell alias workflow | Our Approach |
|---------|---------------------------|--------------------------|--------------|
| Multi-upstream routing | Single base URL only | Manual env switching | Wrapper plus LiteLLM gateway |
| Session stickiness | Not a gateway concern | Depends on user discipline | Explicit session registry |
| Observability | Limited without extra setup | Almost none | Prometheus plus Grafana |
| Pro fallback control | Manual login/env handling | Manual, error-prone | Named auth profiles plus cutover actions |

## Sources

- Official Claude Code docs on setup, auth, and env behavior
- Official LiteLLM docs on proxy mode and routing capabilities
- Official Prometheus and Grafana docs for metrics and dashboard provisioning
- Empirical probe results from the current project brief (RAM/MGR model discovery and inference behavior)

---
*Feature research for: local Claude Code routing gateway and control plane*
*Researched: 2026-04-14*
