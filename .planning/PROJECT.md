# RoubinClaude

## What This Is

RoubinClaude is a local-only routing and control layer for Claude Code CLI on Fedora Linux. It introduces a dedicated `rclaude` entrypoint, sends API-backed sessions through LiteLLM to the RAM and MGR upstreams, and keeps each session stable until an explicit failover occurs. The same local stack also exposes a localhost dashboard for routing controls, metrics, and session-level fallback into Claude Pro auth profiles.

## Core Value

Starting a Claude Code session should reliably land on the right backend, stay stable for the full session, and remain operator-controllable when the API pool stops being trustworthy.

## Requirements

### Validated

(None yet -- ship to validate)

### Active

- [ ] Route Claude Code sessions through a single `rclaude` wrapper and local LiteLLM gateway.
- [ ] Keep routing sticky per Claude launch while allowing controlled session-level fallback into Claude Pro.
- [ ] Provide a localhost dashboard plus Grafana metrics so the operator can see and change routing behavior.
- [ ] Package the stack so it can be recreated cleanly on the same machine with env-based secrets.

### Out of Scope

- Request-level round robin with Claude Pro -- Claude Pro is a whole-session fallback only.
- Latency-based automatic failover -- latency is observed in dashboards, not used as a v1 routing trigger.
- Multi-user or remote-host administration -- this project is for one operator on one local machine.
- Full weighted round robin across all three tiers on day one -- current upstream inference support does not allow a real Opus split across RAM and MGR.

## Context

The operator runs Claude Code CLI locally on Fedora Linux and wants to consolidate multiple upstream billing and proxy sources behind one stable entrypoint. Current known upstreams are `https://ramclouds.me` and `https://manager.devteamos.me`, with tested model support narrowed to:

- RAM: `claude-opus-4.6`, `minimax-m2.7`, and likely `claude-sonnet-4-6-CL`
- MGR: `cx/gpt-5.4`, `cx/gpt-5.1-codex-mini-high`

The confirmed default mapping for v1 is:

- Opus tier -> RAM `claude-opus-4.6`
- Sonnet tier -> MGR `cx/gpt-5.4`
- Haiku tier -> MGR `cx/gpt-5.1-codex-mini-high`

The current Claude Code environment is inconsistent across `~/.claude/settings.json`, shell exports, and aliases. API keys were previously exposed in chat, so post-setup key rotation and removing hardcoded shell secrets are expected follow-up actions. Claude Code does not natively support multi-upstream weighted routing, sticky sessions across providers, or mixed API-pool plus Claude Pro orchestration, so the wrapper layer must own session behavior instead of relying on Claude Code internals.

## Constraints

- **Environment**: Fedora Linux, local-only usage, one operator -- the stack must work comfortably on the existing machine without remote infrastructure.
- **Entry Point**: `rclaude` is the only supported launcher -- avoids scattered alias logic and centralizes policy enforcement.
- **Routing Policy**: Session stickiness is per `claude` launch -- matches the user's mental model of a session.
- **Fallback Policy**: Automatic fallback occurs only after 6 retries with exponential backoff; manual fallback can also be triggered from the dashboard -- this is the agreed control model.
- **Claude Pro Integration**: Claude Pro must be handled as a wrapper-managed auth/profile target, not as request-level pool traffic -- preserves context stability.
- **Observability**: Dashboard, Prometheus metrics, and Grafana dashboards are mandatory for v1 -- observability is not optional polish.
- **Security**: Secrets should move into `.env` or equivalent runtime-managed files -- hardcoded shell credentials are not acceptable long term.
- **Deployment**: The stack should be reproducible via Docker Compose -- reinstallability matters more than minimal process count.
- **Model Reality**: Route design must respect tested inference behavior, not just `/v1/models` metadata -- MGR Opus and Sonnet aliases have already shown unsupported inference behavior.

## Current State

Phase 1 is complete: the repo now contains the local Docker Compose scaffold, env contract, localhost-only default bindings, a minimal FastAPI control plane, and bootstrap/healthcheck scripts that later phases can extend.

Live bootstrap confirmation is still tracked in `.planning/phases/01-local-stack-foundation/01-HUMAN-UAT.md` because this workspace does not currently have a populated `.env` for the final on-machine verification run.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Use LiteLLM as the API gateway | It provides one local API surface plus retries, routing primitives, spend tracking, and admin UI hooks | Phase 1 scaffolded the LiteLLM proxy service and versioned config as the gateway baseline |
| Use `rclaude` as the single entrypoint | Centralizing launch behavior is cleaner than maintaining multiple shell aliases and env overrides | -- Pending |
| Define a session as one `claude` process launch | This matches the operator's stated stickiness expectation | -- Pending |
| Keep latency observable but not actionable in v1 | The operator does not want automatic latency-threshold routing behavior | -- Pending |
| Fail over to Claude Pro only at session scope | Request-level mixing with Claude Pro would undermine context stability | -- Pending |
| Manage Claude Pro through wrapper-owned auth profiles | The operator explicitly chose profile abstraction over relying on one ambient login state | -- Pending |
| Start with fixed tier mapping instead of real weighted splits | Current upstream inference support makes fixed routing the only dependable default | -- Pending |
| Deploy the stack with Docker Compose and env files | Clean reinstallability and secret hygiene are both required | Phase 1 committed the Compose stack, env contract, bootstrap flow, and health checks |
| Keep dashboard access on localhost only | This is a single-user local control plane, not a shared service | Phase 1 binds LiteLLM, Prometheus, Grafana, and control-plane ports to `127.0.0.1` by default |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? -> Move to Out of Scope with reason
2. Requirements validated? -> Move to Validated with phase reference
3. New requirements emerged? -> Add to Active
4. Decisions to log? -> Add to Key Decisions
5. "What This Is" still accurate? -> Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check -- still the right priority?
3. Audit Out of Scope -- reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-04-14 after Phase 1 completion*
