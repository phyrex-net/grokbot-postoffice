# Reply-return design — v0.1 (not implemented)

This file describes what a real reply-return must do. It is **not implemented** in v0.1.

## Responsibilities

1. **Read outbox** from `outbox/*.md` files.
2. **Post** each reply to Grok Bot via `grokbot_ask(reply_to=original_id)`.
3. **Record** success/failure in `ledger.jsonl` with status `replied` or `failed`.
4. **Delete** the outbox file after successful reply.

## Not in v0.1

- No HTTP endpoint
- No retry mechanism beyond outbox file persistence
- No circuit breaker
- No metrics export
