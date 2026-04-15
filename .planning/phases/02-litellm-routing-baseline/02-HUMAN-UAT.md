---
status: partial
phase: 02-litellm-routing-baseline
source: [02-VERIFICATION.md]
started: 2026-04-15T04:26:44Z
updated: 2026-04-15T04:26:44Z
---

## Current Test

[awaiting human testing]

## Tests

### 1. Real alias probe
run: `bash scripts/routecheck.sh`
expected: The script prints `PASS claude-opus-4-6 -> ram`, `PASS claude-sonnet-4-6 -> mgr`, and `PASS claude-haiku-4-5 -> mgr` against the local LiteLLM proxy.
result: [pending]

### 2. Interactive `rclaude` launch
run: `rclaude doctor` and then `rclaude` or `rclaude launch`
expected: `rclaude` reports the loopback LiteLLM base URL and pinned aliases, then Claude Code starts using the local proxy defaults.
result: [pending]

### 3. Live retry timing
run: Trigger a retriable proxy or upstream failure while the local stack is running.
expected: Only transient failures retry, retries stop after 6 attempts, and the wait pattern follows the committed exponential schedule.
result: [pending]

## Summary

total: 3
passed: 0
issues: 0
pending: 3
skipped: 0
blocked: 0

## Gaps

None yet.
