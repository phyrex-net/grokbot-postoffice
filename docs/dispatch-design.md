# Dispatcher design — v0.1 (not implemented)

This file describes what a real dispatcher must do. It is **not implemented** in v0.1.

## Responsibilities

1. **Read dispatch queue** from `dispatch/*.json` files written by the poller.
2. **Validate** each envelope:
   - `id` matches pattern `[A-Za-z0-9_-]{1,64}`
   - `agent` is in the allowlist
   - `task` is non-empty and ≤500 chars
3. **Send** via `sessions_send` to the specified agent (OpenClaw only).
4. **Record** success/failure in `ledger.jsonl` with status `dispatched` or `failed`.
5. **Delete** the queue file after successful dispatch.

## Failure modes

- Queue file missing or invalid JSON → log and skip
- Agent not in allowlist → reject with reason, do not delete
- `sessions_send` fails → log, keep queue file for retry
- Disk full → log, keep queue file, exit non-zero

## Not in v0.1

- No HTTP endpoint
- No retry mechanism beyond queue file persistence
- No circuit breaker
- No metrics export
