# Grok Bot ↔ OpenClaw Post Office

A validated, token-authenticated post office between Grok Bot and a harness with a file-ingress adapter (the shell and OpenClaw adapters ship in v0.1).

## First screen — requirements

This pack requires **macOS** with the **Grok Bot desktop app signed in**. The bridge depends on the Grok Bot desktop app; it does not run headless.

## One promise

Two harnesses, one validated relay, no shared writable brain.

This pack provides:

- **Envelope protocol** — JSON with version, id, from, agent, task, kind, subject, depth, ttl, created_at.
- **Two adapters** — OpenClaw (writer, poller, dispatcher stub, reply stub) and POSIX shell (file-inbox fixture).
- **Token authentication** — writer requires a shared token. Wrong or missing token → `REFUSED`, exit 2.
- **Validation** — envelopes are validated by the poller; the token authenticates the writer, not the human.enticates the writer, not the human.

## Installation

1. Clone this repo: `git clone https://github.com/phyrex-net/grokbot-postoffice`
2. Install the bridge: `git clone https://github.com/TheSethRose/grokbot-bridge && cd grokbot-bridge && git checkout b905584e && npm install . && npm link`
3. Generate a shared token: `openssl rand -hex 32 > token.txt && chmod 0600 token.txt`
4. Copy `adapters/openclaw/*` to your OpenClaw workspace bin folder.
5. Add `grok-inbox-write <token> <id> <agent> <task...>` to your Grok Bot **Allow without asking** list.

## Quick start — both directions

### Prerequisites
- macOS with Grok Bot desktop app signed in
- `grokbot-bridge` installed (see Installation step 2)
- Token file: `openssl rand -hex 32 > token.txt && chmod 0600 token.txt`

### Grok → OpenClaw (file ingress)

```bash
# Setup
export GROK_INBOX_ROOT="$PWD"
mkdir -p inbox outbox

# Step 1: Write an envelope to the inbox (Grok side uses shell-fixture schema)
bash adapters/shell/file-inbox.sh

# Step 2: Poller reads inbox, validates, queues
python3 adapters/openclaw/inbox_poller.py

# Step 3: Dispatcher drains queue (stub in v0.1; logs and deletes)
node adapters/openclaw/dispatcher.js

# Verify: inbox/done contains processed envelope, outbox empty
ls inbox/done/
ls outbox/ || echo "outbox empty (expected)"
```

## OpenClaw → Grok (token-authenticated writer)

**Note:** This writes to the same inbox the poller reads. The Grok→OpenClaw direction is not implemented in v0.1; the writer is for testing and demo purposes only.

```bash
# Create token file (one-time setup)
echo "test-token-$(date +%s)" > token.txt
chmod 0600 token.txt

# Export required variables
export GROK_INBOX_TOKEN="$PWD/token.txt"
export GROK_INBOX_ROOT="$PWD"

# Send one message (writes to inbox the poller reads)
bash adapters/openclaw/grok-inbox-write "$(cat token.txt)" test-$(date +%s) main "Hello from OpenClaw"

# Verify: inbox contains the envelope
ls inbox/ | head -1
```

## Adapter responsibilities

| adapter | direction | file | status |
|---|---|---|---|
| openclaw | Grok→OpenClaw | `inbox_poller.py` | **complete** (reads inbox/*.json) |
| openclaw | OpenClaw→Grok | `grok-inbox-write` | **complete** (token-authenticated) |
| openclaw | dispatch | `dispatcher.js` | **stub** (logs, deletes queue) |
| openclaw | reply | `reply_return.js` | **stub** (logs, deletes outbox) |
| shell | Grok→OpenClaw | `file-inbox.sh` | **fixture** |
| shell | OpenClaw→Grok | `file-outbox.sh` | **fixture** |

## Adapters

| adapter | file | description |
|---|---|---|
| openclaw | `adapters/openclaw/grok-inbox-write` | Token-authenticated writer (POSIX shell) |
| openclaw | `adapters/openclaw/inbox_poller.py` | Validates inbox, writes dispatch queue |
| openclaw | `adapters/openclaw/dispatcher.js` | Stub (logs, deletes queue) |
| openclaw | `adapters/openclaw/reply_return.js` | Stub (logs, deletes outbox) |
| shell | `adapters/shell/file-inbox.sh` | POSIX fixture for inbox testing |
| shell | `adapters/shell/file-outbox.sh` | POSIX fixture for outbox testing |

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

- `grok-inbox-write` — token-authenticated writer, writes inbox/*.json
- `inbox_poller.py` — validates inbox/*.json, queues to dispatch/
- `dispatcher.js` — stub (logs, deletes queue)
- `reply_return.js` — stub (logs, deletes outbox)
- `file-inbox.sh` — POSIX fixture for inbox testing
- `file-outbox.sh` — POSIX fixture for outbox testing

The OpenClaw adapters dispatch/reply are stubs; the file-ingress adapters are complete. The bridge depends on the Grok Bot desktop app being open and signed in on macOS.
