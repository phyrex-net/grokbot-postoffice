# Grok Bot ↔ OpenClaw Post Office

A validated, token-authenticated post office between Grok Bot and a harness with a file-ingress adapter (the shell and OpenClaw adapters ship in v0.1).

## First screen — requirements

This pack requires **macOS** with the **Grok Bot desktop app signed in**. The bridge depends on the Grok Bot desktop app; it does not run headless.

## One promise

Two harnesses, one validated relay (Grok→OpenClaw in v0.1), no shared writable brain.

This pack provides:

- **Envelope protocol** — JSON with version, id, from, agent, task, kind, subject, depth, ttl, created_at.
- **Two adapters** — OpenClaw (writer, poller).
- **Token authentication** — writer requires a shared token. Wrong or missing token → `REFUSED`, exit 2.
- **Validation** — envelopes are validated by the poller; the token authenticates the writer, not the human.

## Installation

1. Clone this repo: `git clone https://github.com/phyrex-net/grokbot-postoffice`
2. Generate a shared token: `openssl rand -hex 32 > token.txt && chmod 0600 token.txt`
3. Copy `adapters/openclaw/*` to your OpenClaw workspace bin folder.
4. Add `grok-inbox-write <token> <id> <agent> <task...>` to your Grok Bot **Allow without asking** list.

## Quick start — both directions

### Prerequisites
- macOS with Grok Bot desktop app signed in
- `grokbot-bridge` installed (see Installation step 2)
- Token file: `openssl rand -hex 32 > token.txt && chmod 0600 token.txt`

### Grok → OpenClaw (file ingress)

1. **Setup:** Copy `grok-inbox-write` to your Grok host, add it to **Allow without asking**, set `GROK_INBOX_ROOT`.
2. **Produce an envelope** (run from Grok host):
   ```bash
   export GROK_INBOX_ROOT="$HOME/grok-inbox"
   mkdir -p "$GROK_INBOX_ROOT/inbox"
   bash grok-inbox-write "$(cat token.txt)" grok-test-$(date +%s) main "Hello from Grok Bot"
   ```
3. **Poll on OpenClaw host:**
   ```bash
   export GROK_INBOX_ROOT="$PWD"
   mkdir -p inbox outbox
   python3 adapters/openclaw/inbox_poller.py
   ```
4. **Verify:** `ls inbox/done/` shows processed envelopes.

### Notes
- The Grok→OpenClaw direction is implemented in v0.1 via the local producer command above.
- The dispatcher/reply half (OpenClaw→Grok) is documented in docs/, not implemented.
- The bridge (`grokbot-bridge`) is a v0.2 egress dependency and is not required for v0.1.

## Adapter responsibilities

| adapter | direction | file | status |
|---|---|---|---|
| openclaw | Grok→OpenClaw | `inbox_poller.py` | **complete** (reads inbox/*.json) |
| openclaw | Grok→OpenClaw | `grok-inbox-write` | **complete** (writes inbox/*.json for poller to read) |
| shell | Grok→OpenClaw | `file-inbox.sh` | fixture (removed in v0.1; see docs/grok-side.md) |
| shell | OpenClaw→Grok | `file-outbox.sh` | fixture (removed in v0.1) |

## Adapters

| adapter | file | description |
|---|---|---|
| openclaw | `adapters/openclaw/grok-inbox-write` | Token-authenticated writer (writes inbox/*.json for poller) |
| openclaw | `adapters/openclaw/inbox_poller.py` | Validates inbox, writes dispatch queue |
| shell | `adapters/shell/file-inbox.sh` | POSIX fixture (removed in v0.1; see docs/grok-side.md) |
| shell | `adapters/shell/file-outbox.sh` | POSIX fixture (removed in v0.1) |

## Security

- **Token authentication** — writer requires a shared token. Wrong or missing token → `REFUSED`, exit 2.
- **Token rotation** — update `token.txt`, old token immediately refused.
- **No personal paths** — all paths use environment variables or defaults.
- **No fleet IDs** — this pack contains no bot ids from your estate.
- **No secrets in logs** — token is passed as argv[1]; never written to logs.
- **File permissions** — writers set `chmod 0600` on envelope files.

## License

MIT — see LICENSE.

## Attribution

Phyrex (https://phyrex.net/)

## Status

**v0.1 — validated envelope protocol, file-ingress adapters.**

- `grok-inbox-write` — token-authenticated writer, writes inbox/*.json for poller to read
- `inbox_poller.py` — validates inbox/*.json, queues to dispatch/
- `file-inbox.sh` — POSIX fixture for inbox testing
- `file-outbox.sh` — POSIX fixture for outbox testing

v0.1 ships Grok→OpenClaw (writer + poller); the dispatch/reply half is documented in docs/, not implemented. The bridge is a v0.2 egress dependency.
