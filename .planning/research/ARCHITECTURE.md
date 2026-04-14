# Architecture Research

**Domain:** Local Claude Code routing gateway and control plane
**Researched:** 2026-04-14
**Confidence:** MEDIUM

## Standard Architecture

### System Overview

```text
┌──────────────────────────────────────────────────────────────┐
│                     Operator Terminal                        │
│                 `rclaude` session launch                     │
├──────────────────────────────────────────────────────────────┤
│            Wrapper / Local Control Plane Layer              │
│  ┌────────────────┐  ┌────────────────────┐  ┌───────────┐  │
│  │ Session picker │  │ Auth profile logic │  │ Metrics    │  │
│  └───────┬────────┘  └──────────┬─────────┘  └─────┬─────┘  │
│          │                      │                   │        │
├──────────┴──────────────────────┴───────────────────┴────────┤
│                        LiteLLM Proxy                         │
│              Model aliases, retries, upstream config         │
├──────────────────────────────────────────────────────────────┤
│                   Upstreams and State Stores                 │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐  │
│  │ RAM upstream │  │ MGR upstream │  │ SQLite session DB  │  │
│  └──────────────┘  └──────────────┘  └────────────────────┘  │
├──────────────────────────────────────────────────────────────┤
│                    Observability Services                    │
│      Prometheus scrape targets + Grafana dashboards          │
└──────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility | Typical Implementation |
|-----------|----------------|------------------------|
| `rclaude` launcher | Starts Claude Code with the right profile, env, and session metadata | Python CLI wrapper around `claude` |
| Session/control API | Persists session state and handles dashboard mutations | FastAPI on localhost |
| LiteLLM proxy | Presents one local API surface and routes to RAM/MGR | Dockerized LiteLLM with versioned config |
| Session store | Tracks active sessions, defaults, profile bindings, and cutover state | SQLite with file-based backups |
| Metrics pipeline | Collects and visualizes routing, retry, fallback, token, and spend metrics | Prometheus plus Grafana |

## Recommended Project Structure

```text
compose/
├── docker-compose.yml          # LiteLLM, Prometheus, Grafana, optional helper services
├── .env.example                # Documented env contract
└── volumes/                    # Named-volume notes and bootstrap helpers

config/
├── litellm/
│   └── config.yaml             # Model aliases, upstream definitions, retry settings
├── prometheus/
│   └── prometheus.yml          # Scrape config
└── grafana/
    ├── provisioning/           # Datasources and dashboards as code
    └── dashboards/             # Versioned dashboard JSON

src/
├── rclaude/                    # CLI entrypoint and Claude launch logic
├── control_plane/              # Local HTTP API and session mutations
├── session_store/              # State persistence and locking
└── shared/                     # Config models, constants, helpers

state/
└── runtime/                    # Local runtime files if needed outside SQLite

scripts/
└── bootstrap.sh                # First-run setup and verification helpers
```

### Structure Rationale

- **`compose/`:** Keeps infrastructure startup reproducible and versioned.
- **`config/`:** Separates operator-editable configuration from application code.
- **`src/`:** Isolates launcher, control plane, and persistence concerns so auth/profile logic does not sprawl.
- **`state/`:** Makes runtime state explicit instead of hiding it in shell globals or undocumented dotfiles.

## Architectural Patterns

### Pattern 1: Session-Scoped Route State

**What:** Choose route/profile once per `rclaude` launch, then persist it as session state.
**When to use:** Always, because the operator defines a session as one `claude` process launch.
**Trade-offs:** Simpler mental model and better context stability, but requires a state store and explicit failover path.

### Pattern 2: Profile-Based Auth Switching

**What:** Treat API billing routes and Claude Pro as named profiles resolved by the wrapper, each with its own config root.
**When to use:** Whenever the project needs to change auth behavior without mutating global shell state.
**Trade-offs:** Cleaner and safer than ad hoc env edits, but requires careful handling of Claude Code auth precedence and explicit `CLAUDE_CONFIG_DIR` management.

### Pattern 3: Config-as-Code for Ops Surfaces

**What:** Keep LiteLLM, Prometheus, and Grafana configuration under version control.
**When to use:** From the start, because reproducible reinstall is a core requirement.
**Trade-offs:** Slightly more upfront structure, but far easier recovery and auditing later.

## Data Flow

### Request Flow

```text
Operator runs `rclaude`
    ↓
Wrapper resolves session id + default tier/profile
    ↓
Wrapper launches Claude Code with per-session env/config
    ↓
Claude Code sends model requests to LiteLLM local base URL
    ↓
LiteLLM routes to RAM or MGR
    ↓
Responses return through LiteLLM to Claude Code
```

### Control Flow

```text
Dashboard action
    ↓
Local control API
    ↓
Session/default config store
    ↓
Wrapper/LiteLLM observe updated state
    ↓
Future sessions or active-session cutover follow new policy
```

### Key Data Flows

1. **Session launch flow:** wrapper assigns a stable session id and chooses the initial route/profile before Claude Code starts.
2. **Failover flow:** retry exhaustion or manual dashboard action updates the session record and relaunch/cutover logic targets the Claude Pro profile.
3. **Telemetry flow:** wrapper and LiteLLM both emit metrics labeled with the same session identifier so Grafana can explain what happened.

## Scaling Considerations

| Scale | Architecture Adjustments |
|-------|--------------------------|
| Single operator on one machine | Current design is sufficient; keep everything on localhost |
| Multiple local sessions in parallel | Add stronger locking around session store and dashboard mutations |
| Multiple users or remote hosts | Re-architect with real auth, remote networking, and probably a shared database |

### Scaling Priorities

1. **First bottleneck:** auth/profile correctness, not throughput -- wrong env handling will break fallback long before CPU limits matter.
2. **Second bottleneck:** state consistency between wrapper and dashboard -- solve with durable store and explicit session lifecycle rules.

## Anti-Patterns

### Anti-Pattern 1: Expecting LiteLLM to own session stickiness

**What people do:** Assume the gateway alone can infer Claude Code session boundaries and keep provider affinity cleanly.
**Why it's wrong:** LiteLLM routes requests, but the desired session semantics are wrapper-specific and tied to how `claude` is launched.
**Do this instead:** Keep session lifecycle, profile selection, and failover ownership in the wrapper/control plane.

### Anti-Pattern 2: Reconfiguring global Claude Code settings per session

**What people do:** Rewrite shell exports or user settings to switch providers.
**Why it's wrong:** It creates drift across projects and makes active-session behavior impossible to reason about.
**Do this instead:** Launch child processes with explicit per-session env/config and keep defaults in the control plane.

## Integration Points

### External Services

| Service | Integration Pattern | Notes |
|---------|---------------------|-------|
| LiteLLM Proxy | Local HTTP base URL used by Claude Code | Must stay compatible with the model APIs Claude Code actually calls |
| RAM upstream | OpenAI-compatible upstream behind LiteLLM | Only route tested inference-capable models |
| MGR upstream | OpenAI-compatible upstream behind LiteLLM | `/v1/models` support is not enough; inference behavior must be validated |
| Claude Code auth | Wrapper-managed local profile selection | API key env must be removed when targeting subscription-backed Claude Pro, and separate `CLAUDE_CONFIG_DIR` roots should isolate credentials |

### Internal Boundaries

| Boundary | Communication | Notes |
|----------|---------------|-------|
| `rclaude` ↔ control API | HTTP or direct library call | Keep launch path explicit and testable |
| control API ↔ session store | Direct DB access | Must be atomic for active-session changes |
| control API ↔ LiteLLM config | File regeneration and controlled reload | Distinguish future-session defaults from live-session state |

## Sources

- Official LiteLLM proxy and deployment docs
- Official Claude Code auth, setup, and env-var docs
- Official Docker Compose, Prometheus, and Grafana docs
- Empirical upstream probing from the project brief

---
*Architecture research for: local Claude Code routing gateway and control plane*
*Researched: 2026-04-14*
