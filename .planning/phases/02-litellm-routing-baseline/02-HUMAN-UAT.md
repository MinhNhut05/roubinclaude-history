# Phase 2 Human UAT

This checklist is the final proof path for `ROUTE-01` until the project has a safe noninteractive Claude Code startup check.

1. If `.env` does not exist yet, run `cp .env.example .env`.
2. Fill `.env` with real `RAM_BASE_URL`, `RAM_API_KEY`, `MGR_BASE_URL`, `MGR_API_KEY`, and `LITELLM_MASTER_KEY` values.
3. Run `bash scripts/bootstrap.sh`.
4. Run `bash scripts/routecheck.sh`.
5. Run `rclaude doctor`.
6. Launch a real session with `rclaude` or `rclaude launch`.
7. Confirm Claude Code starts successfully on the operator machine.
8. Confirm the session is using the local proxy defaults rather than a direct upstream:
   `ANTHROPIC_BASE_URL` points at `http://127.0.0.1:${LITELLM_PORT}` and the default aliases are `claude-opus-4-6`, `claude-sonnet-4-6`, and `claude-haiku-4-5`.

Manual UAT remains required for `ROUTE-01` because the final target is an interactive Claude Code startup path, and this phase does not yet provide a safe fully automated end-to-end session launch check.
