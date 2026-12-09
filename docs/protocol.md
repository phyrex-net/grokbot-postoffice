# Envelope protocol

## JSON schema

```json
{
  "v": 1,
  "id": "uuid-or-slug",
  "from": "agent-or-system-id",
  "agent": "agent-in-allowlist",
  "task": "text, <=500 chars",
  "kind": "request|reply|note",
  "subject": "one line",
  "depth": 1,
  "ttl": 86400,
  "created_at": "ISO-8601"
}
```

## Fields

| field | type | requirement | description |
|---|---|---|---|
| `v` | number | required | Protocol version. Current: `1`. |
| `id` | string | required | Unique id; `[A-Za-z0-9_-]{1,64}`. Idempotent by id. |
| `from` | string | required | Sender id. Not verified; the token authenticates the writer. |
| `agent` | string | required | Recipient agent id. Must be in the allowlist. |
| `task` | string | required | Task text, max 500 chars. This becomes the writer's task. |
| `kind` | string | required | `request`, `reply`, or `note`. |
| `subject` | string | required | One-line subject. |
| `depth` | number | required | Reply depth. Max `2`. A reply to a reply is refused. |
| `ttl` | number | required | Time-to-live in seconds. Validated and carried in v0.1; expiry is enforced by the dispatcher, not the poller. |
| `created_at` | string | required | ISO-8601 timestamp. |

## Rules

1. **Postmasters never execute envelope content.** No shell, no tool call named in the task text, no URL fetch.
2. **Recipient allowlist** — unknown `agent` → reject. The rejection is written to `inbox/rejected/`. The envelope does not include a recipient-specific response channel.
3. **Idempotency by `id`** — the poller deduplicates by id from ledger; the writer uses timestamped filenames (`${ID}-${TIMESTAMP}.json`) which can create duplicate ids. The poller rejects by ledger id, not filename. This is a poller property, not a protocol rule.
4. **Depth ≤ 2**: request → reply. A reply to a reply is dropped.
5. **Receipt** — every handoff gets a receipt (ledger entry) or it is not delivered. Note: dispatch/reply are stubs in v0.1.
6. **Token authentication** — writer requires a shared token; wrong or missing token → `REFUSED`, exit 2.

## Envelope validation

Two code paths validate envelopes:

1. **Grok writer** (`grok-inbox-write`): id format, agent format, task 1–500 chars; emits the envelope with a JSON encoder (the task is data, never syntax); claims the filename with shell noclobber and writes `${GROK_INBOX_ROOT}/inbox/${ID}-${TIMESTAMP}.json` with `chmod 0600`. The allowlist check is performed by the poller, not the writer.
2. **OpenClaw poller** (`inbox_poller.py`): re-parses every file and checks `v`, `id`, `agent` (allowlist), `task`, `kind`, `subject`, `from`, `created_at`, `depth` (integer 0–2) and `ttl` (positive integer); rejects duplicates by id; moves bad files to `inbox/rejected/`.

There is no other validator.
