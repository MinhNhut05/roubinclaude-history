<!-- GSD:project-start source:PROJECT.md -->
## Project

**RoubinClaude**

RoubinClaude is a local-only routing and control layer for Claude Code CLI on Fedora Linux. It introduces a dedicated `rclaude` entrypoint, sends API-backed sessions through LiteLLM to the RAM and MGR upstreams, and keeps each session stable until an explicit failover occurs. The same local stack also exposes a localhost dashboard for routing controls, metrics, and session-level fallback into Claude Pro auth profiles.

**Core Value:** Starting a Claude Code session should reliably land on the right backend, stay stable for the full session, and remain operator-controllable when the API pool stops being trustworthy.

### Constraints

- **Environment**: Fedora Linux, local-only usage, one operator -- the stack must work comfortably on the existing machine without remote infrastructure.
- **Entry Point**: `rclaude` is the only supported launcher -- avoids scattered alias logic and centralizes policy enforcement.
- **Routing Policy**: Session stickiness is per `claude` launch -- matches the user's mental model of a session.
- **Fallback Policy**: Automatic fallback occurs only after 6 retries with exponential backoff; manual fallback can also be triggered from the dashboard -- this is the agreed control model.
- **Claude Pro Integration**: Claude Pro must be handled as a wrapper-managed auth/profile target, not as request-level pool traffic -- preserves context stability.
- **Observability**: Dashboard, Prometheus metrics, and Grafana dashboards are mandatory for v1 -- observability is not optional polish.
- **Security**: Secrets should move into `.env` or equivalent runtime-managed files -- hardcoded shell credentials are not acceptable long term.
- **Deployment**: The stack should be reproducible via Docker Compose -- reinstallability matters more than minimal process count.
- **Model Reality**: Route design must respect tested inference behavior, not just `/v1/models` metadata -- MGR Opus and Sonnet aliases have already shown unsupported inference behavior.
<!-- GSD:project-end -->

<!-- GSD:stack-start source:research/STACK.md -->
## Technology Stack

## Recommended Stack
### Core Technologies
| Technology | Version | Purpose | Why Recommended |
|------------|---------|---------|-----------------|
| LiteLLM Proxy | v1.81.x stable | Local OpenAI-compatible gateway in front of RAM and MGR | Official docs confirm proxy mode, retry/fallback logic, spend tracking, and admin UI support, which match the router role needed here. |
| Python | 3.12+ | Runtime for the `rclaude` launcher and local control-plane service | Process launching, env isolation, auth profile switching, and local API glue are simpler in one scripting/runtime layer than in shell aliases. |
| FastAPI | 0.115+ | Local control-plane HTTP service for dashboard actions and session control | A small localhost API is the cleanest bridge between dashboard controls and long-lived session state. |
| SQLite | 3.x | Local session store and control-plane state | Single-user localhost scope does not justify a heavier shared database for wrapper-owned state. |
| Docker Compose | v2 | Reproducible multi-service deployment for LiteLLM, Prometheus, and Grafana | Official Compose docs make volumes and service wiring straightforward for clean reinstallability. |
| Prometheus | v3.9.x | Metric collection and retention for proxy plus wrapper telemetry | Prometheus is the standard local scrape-and-store layer for service metrics and works well with static localhost targets. |
| Grafana OSS | v12.4.x | Dashboarding and local operator UI for metrics views | Official Grafana provisioning guidance supports checking dashboards and datasources into version control for reproducible local installs. |
### Supporting Libraries
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Typer | 0.16+ | Build the `rclaude` CLI entrypoint | Use for typed CLI flags, profile selection, and session bootstrap. |
| Pydantic | 2.11+ | Validate route config, session state, and dashboard mutations | Use whenever config or session documents are loaded from files or HTTP payloads. |
| SQLModel or SQLAlchemy | 0.0.22+ / 2.0+ | Persist session metadata in SQLite | Use if JSON files become too fragile for concurrent dashboard plus wrapper access. |
| `prometheus-client` | 0.23+ | Expose wrapper and control-plane metrics | Use to publish session, retry, fallback, and profile-switch counters on a local `/metrics` endpoint. |
| `httpx` | 0.28+ | Internal calls from wrapper/control plane to LiteLLM and health endpoints | Use for config validation, health probes, and optional active-session control actions. |
### Development Tools
| Tool | Purpose | Notes |
|------|---------|-------|
| `uv` | Python dependency and virtualenv management | Keeps the wrapper/control-plane runtime reproducible without hand-managed venv steps. |
| `docker compose` | Start and stop the full local gateway stack | Named volumes should persist Grafana and Prometheus data between restarts. |
| `claude doctor` | Validate Claude Code installation and auth behavior | Useful during profile-switch implementation to verify what auth mode a launched session actually sees. |
| `CLAUDE_CONFIG_DIR` | Isolate Claude Code credentials, settings, and session history per profile | Official docs explicitly describe it as the way to run multiple accounts side by side. |
## Installation
# Python control plane and wrapper
# Local gateway/metrics stack
## Alternatives Considered
| Recommended | Alternative | When to Use Alternative |
|-------------|-------------|-------------------------|
| LiteLLM Proxy | Custom reverse proxy/router | Only use a custom proxy if LiteLLM cannot expose the route controls or metrics needed after validation. |
| Python control plane | Node.js/TypeScript control plane | Reasonable if later repo conventions or ecosystem needs favor Node, but not required for a local-first v1. |
| SQLite session state | Flat JSON files | Acceptable for a quick prototype, but unsafe once dashboard writes and live session updates happen concurrently. |
| Docker Compose stack | Hand-run local daemons | Only for throwaway experiments; it conflicts with the user's clean reinstall goal. |
## What NOT to Use
| Avoid | Why | Use Instead |
|-------|-----|-------------|
| Shell aliases plus exported globals as the primary router | Hard to audit, hard to switch atomically, and easy to leave stale auth/env behind | `rclaude` plus a dedicated config/state layer |
| Request-level Claude Pro traffic in the same load-balancer pool | Breaks the agreed session-level fallback model and complicates context stability | Session-wide cutover into a named Claude Pro profile |
| Latency-threshold auto-failover in v1 | The operator explicitly does not want it driving routing decisions right now | Expose latency as an observable metric only |
| Remote-host or Kubernetes deployment for v1 | Adds complexity with no user value in a single-machine local setup | Local Docker Compose |
## Stack Patterns by Variant
- Keep Grafana for observability and build a minimal FastAPI control surface for mutations.
- Because Grafana is strong at visualization, while a tiny localhost API is easier for stateful actions like active-session cutover.
- Use separate `CLAUDE_CONFIG_DIR` roots for API-backed and Claude Pro profiles.
- Because official Claude Code docs support multiple config directories side by side, which is safer than rewriting one shared login state.
- Use the custom control plane mostly for session state and Claude Pro profile switching.
- Because LiteLLM already handles gateway-side metrics and model configuration better than a second bespoke admin surface.
## Version Compatibility
| Package A | Compatible With | Notes |
|-----------|-----------------|-------|
| LiteLLM Proxy v1.81.x | Docker Compose v2 | Recommended deployment path in official LiteLLM docs is Docker-based. |
| Grafana OSS v12.4.x | Prometheus v3.9.x | Standard Prometheus datasource plus provisioning workflow is well supported. |
| Python 3.12+ | FastAPI 0.115+, Pydantic 2.x | Stable baseline for local API/service work. |
## Sources
- https://docs.litellm.ai/ -- verified proxy mode, OpenAI-compatible API surface, retry/fallback support, spend tracking, and Docker deployment path
- https://github.com/BerriAI/litellm/releases -- verified current stable release line for version pinning
- https://code.claude.com/docs/en/setup -- verified Claude Code account types and installation behavior
- https://code.claude.com/docs/en/settings -- verified official settings hierarchy for user and project config
- https://code.claude.com/docs/en/env-vars -- verified that `ANTHROPIC_API_KEY` overrides subscription auth when present, that `ANTHROPIC_BASE_URL` can point Claude Code at a proxy, and that `CLAUDE_CONFIG_DIR` supports multiple side-by-side config roots
- https://docs.docker.com/reference/compose-file/volumes/ -- verified Compose-managed persistence patterns
- https://prometheus.io/docs/prometheus/2.53/configuration/configuration/ -- verified standard scrape configuration model
- https://grafana.com/tutorials/provision-dashboards-and-data-sources/ -- verified config-as-code provisioning pattern for datasources and dashboards
<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->
## Conventions

Conventions not yet established. Will populate as patterns emerge during development.
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->
## Architecture

Architecture not yet mapped. Follow existing patterns found in the codebase.
<!-- GSD:architecture-end -->

<!-- GSD:skills-start source:skills/ -->
## Project Skills

No project skills found. Add skills to any of: `.claude/skills/`, `.agents/skills/`, `.cursor/skills/`, or `.github/skills/` with a `SKILL.md` index file.
<!-- GSD:skills-end -->

<!-- GSD:workflow-start source:GSD defaults -->
## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd-quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd-debug` for investigation and bug fixing
- `/gsd-execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->



<!-- GSD:profile-start -->
## Developer Profile

> Profile not yet configured. Run `/gsd-profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->
