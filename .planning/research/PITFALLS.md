# Pitfalls Research

**Domain:** Local Claude Code routing gateway and control plane
**Researched:** 2026-04-14
**Confidence:** MEDIUM

## Critical Pitfalls

### Pitfall 1: API env overrides Claude Pro unexpectedly

**What goes wrong:**
An intended Claude Pro session still uses API billing because `ANTHROPIC_API_KEY` or related env survives into the launched process.

**Why it happens:**
Claude Code officially gives precedence to API-key-based auth when the env var is present, so a wrapper that only "adds" Pro config without removing API env will silently do the wrong thing.

**How to avoid:**
Model auth as explicit named profiles backed by separate `CLAUDE_CONFIG_DIR` roots, then launch Claude Code with a fully controlled per-session env. Treat "Pro profile" launches as env-sanitized sessions, not incremental overrides.

**Warning signs:**
`claude doctor` or runtime behavior still shows proxy/API usage when a session was supposed to be on Claude Pro.

**Phase to address:**
Phase 3

---

### Pitfall 2: Using metadata-only model availability for routing

**What goes wrong:**
Roads are configured to models that appear in `/v1/models` but fail at inference time.

**Why it happens:**
Gateway metadata and actual enabled inference paths do not always match, as already observed with MGR's Claude aliases.

**How to avoid:**
Base route defaults on real inference probes, keep health validation scripts in the stack, and require explicit verification before enabling a new model/provider combo.

**Warning signs:**
Requests fail with "unsupported model" even though dashboards or model lists say the model exists.

**Phase to address:**
Phase 2

---

### Pitfall 3: Expecting LiteLLM to provide session stickiness by itself

**What goes wrong:**
Requests are routed, but the product still cannot explain or control session-level provider affinity.

**Why it happens:**
LiteLLM is a gateway/router, while the operator's session concept is "one `claude` launch"; those are not the same layer.

**How to avoid:**
Make the wrapper assign session ids, persist route/profile choices, and own failover semantics. Use LiteLLM for upstream routing primitives only.

**Warning signs:**
You can see request metrics per provider, but you cannot answer "which backend is this active Claude session on?"

**Phase to address:**
Phase 3

---

### Pitfall 4: Dashboard controls mutate defaults but not live state safely

**What goes wrong:**
The dashboard appears to change behavior, but active sessions keep stale state or future sessions pick up partial config.

**Why it happens:**
Defaults for new sessions and state for active sessions are different concerns, yet UI code often mixes them.

**How to avoid:**
Persist defaults and active-session records separately, expose explicit actions for "change future default" versus "cut over this session", and validate write ordering.

**Warning signs:**
Operators cannot predict whether a button affects only new sessions or the current one.

**Phase to address:**
Phase 5

---

### Pitfall 5: Metrics exist but cannot explain failover events

**What goes wrong:**
Prometheus and Grafana show request volume, but the operator still cannot tell why a session moved to Claude Pro.

**Why it happens:**
LiteLLM metrics alone do not capture wrapper-specific session state, retry exhaustion reasons, or profile switches unless the wrapper emits correlated telemetry.

**How to avoid:**
Emit wrapper metrics and logs using the same session identifier that the session store and dashboard expose. Track retry exhaustion and manual cutover as first-class events.

**Warning signs:**
Dashboard users ask "why did this switch?" and only see raw provider error counts with no session storyline.

**Phase to address:**
Phase 6

## Technical Debt Patterns

| Shortcut | Immediate Benefit | Long-term Cost | When Acceptable |
|----------|-------------------|----------------|-----------------|
| Keep secrets in `.zshrc` | Fast to test | Hard rotation, config drift, leaked credentials | Never for the real stack |
| Store session state in ad hoc JSON without locking | Easy prototype | Corruption and race conditions once dashboard writes happen | Only for a throwaway spike |
| Hardcode mappings in aliases | Fast local workaround | No dashboard control, no audit trail, no reproducible install | Never beyond experimentation |

## Integration Gotchas

| Integration | Common Mistake | Correct Approach |
|-------------|----------------|------------------|
| Claude Code auth | Leaving API env set while expecting Pro subscription auth | Launch per-profile child processes with sanitized env and explicit `CLAUDE_CONFIG_DIR` selection |
| RAM/MGR upstreams | Trusting `/v1/models` as proof of usable inference | Probe real message/completions paths before enabling routes |
| Grafana provisioning | Editing dashboards only in the UI | Keep datasource and dashboard definitions versioned in the repo |
| Prometheus scraping | Scraping only LiteLLM and forgetting wrapper metrics | Scrape both gateway and control-plane endpoints |

## Performance Traps

| Trap | Symptoms | Prevention | When It Breaks |
|------|----------|------------|----------------|
| Rebuilding large config on every request | Control actions feel slow and brittle | Separate per-session state from gateway config reloads | As soon as multiple sessions run in parallel |
| Writing synchronous logs on the hot path | Session launches or failovers feel sluggish | Buffer or structure logs and keep metrics cheap | Under repeated retry storms |
| Over-instrumenting every token event first | Noisy metrics with little operator value | Start with session, request, retry, and spend aggregates | Early, even on one machine |

## Security Mistakes

| Mistake | Risk | Prevention |
|---------|------|------------|
| World-readable env or profile files | Token leakage and account compromise | Restrict file permissions and keep secrets outside committed files |
| Binding control plane or Grafana to `0.0.0.0` by default | Local admin surface becomes reachable from the network | Bind localhost only unless explicitly changed later |
| Logging raw auth headers or keys | Secret exposure in logs and dashboards | Redact secrets at the wrapper and reverse-proxy boundaries |

## UX Pitfalls

| Pitfall | User Impact | Better Approach |
|---------|-------------|-----------------|
| Hiding which profile a session is on | Operator loses trust in failover behavior | Show current route/profile prominently in dashboard and logs |
| One button mutates both current and future sessions | Confusing and risky operator experience | Separate active-session actions from default-setting edits |
| Reporting only provider-level errors | Hard to debug session outcomes | Show retry count, last error reason, and fallback trigger per session |

## "Looks Done But Isn't" Checklist

- [ ] **Claude Pro fallback:** Often missing env sanitization -- verify API keys are absent for Pro-targeted launches
- [ ] **LiteLLM routes:** Often missing inference validation -- verify each enabled model path actually completes a request
- [ ] **Dashboard controls:** Often missing separation of live vs future state -- verify both behaviors independently
- [ ] **Metrics:** Often missing wrapper session labels -- verify Grafana can explain a specific failover event

## Recovery Strategies

| Pitfall | Recovery Cost | Recovery Steps |
|---------|---------------|----------------|
| Wrong auth profile active | MEDIUM | Stop session launch path, inspect env/profile resolution, relaunch with sanitized env |
| Unsupported upstream model enabled | LOW | Disable route in config, rerun probe, restore known-good default mapping |
| Dashboard wrote inconsistent state | MEDIUM | Restore last known-good config snapshot and reconcile active sessions from store |
| Missing failover observability | LOW | Add wrapper events/metrics and rebuild Grafana dashboards from versioned config |

## Pitfall-to-Phase Mapping

| Pitfall | Prevention Phase | Verification |
|---------|------------------|--------------|
| API env overrides Claude Pro unexpectedly | Phase 3 | Pro-targeted session launches without API env and behaves as subscription-backed |
| Metadata-only model availability causes bad routes | Phase 2 | Each default route passes real inference probes |
| LiteLLM-only stickiness assumption | Phase 3 | Active sessions expose explicit route/profile ownership |
| Dashboard mutates defaults and live state unsafely | Phase 5 | Manual cutover and future-default changes are independently testable |
| Metrics cannot explain failover | Phase 6 | Grafana can show one session's route, retries, and fallback trigger |

## Sources

- Official Claude Code authentication, setup, and environment-variable docs
- Official LiteLLM proxy docs
- Official Prometheus and Grafana docs
- Empirical behavior observed in the current project brief and endpoint probes

---
*Pitfalls research for: local Claude Code routing gateway and control plane*
*Researched: 2026-04-14*
