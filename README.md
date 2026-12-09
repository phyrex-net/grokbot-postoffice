# Grok Bot ↔ OpenClaw Post Office

A validated, token-authenticated post office (manual producer in v0.1) between Grok Bot and a harness with a file-ingress adapter.

## First screen — requirements

This pack requires POSIX shell and Python 3. macOS with the Grok Bot desktop app is a v0.2 requirement; the bridge is a v0.2 egress dependency.

## One promise

**v0.1 — Grok→OpenClaw with manual producer.** One validated relay, no shared writable brain.

This pack provides:

- **Envelope protocol** — JSON with version, id, from, agent, task, kind, subject, depth, ttl, created_at.
- **One adapter** — OpenClaw (writer and poller are its two files).
- **Token authentication** — writer requires a shared token. Wrong or missing token → `REFUSED`, exit 2.
- **Validation** — envelopes are validated by the poller; the token authenticates the writer, not the human.

## Installation

1. Clone this repo: `git clone https://github.com/phyrex-net/grokbot-postoffice`
2. Generate a shared token: `openssl rand -hex 32 > token.txt && chmod 0600 token.txt`
3. Run the adapters from the repo (no install step). Optionally copy `adapters/openclaw/*` into a folder on your `PATH` and use that path instead.

If you later let a Grok routine run the writer, add its command to Grok Bot's
**Allow without asking** list then — v0.1 is a manual command on the host, so no
Grok-side permission is needed.

## Quick start — Grok → OpenClaw (v0.1, manual producer)

### Prerequisites
- POSIX shell and Python 3
- Token file: `openssl rand -hex 32 > token.txt && chmod 0600 token.txt`

### Grok → OpenClaw (file ingress, same host)

1. **Setup:** Set `GROK_INBOX_ROOT`, add the producer command to **Allow without asking**.
2. **Produce an envelope:**
   ```bash
   export GROK_INBOX_ROOT="$PWD"
   export GROK_INBOX_TOKEN="$PWD/token.txt"
   mkdir -p inbox
   bash adapters/openclaw/grok-inbox-write "$(cat token.txt)" grok-test-$(date +%s) main "Hello from Grok Bot"
   ```
3. **Poll the inbox:**
   ```bash
   export GROK_INBOX_ROOT="$PWD"
   python3 adapters/openclaw/inbox_poller.py
   ```
4. **Verify:** `ls inbox/done/` shows processed envelopes.

### Notes
- The Grok→OpenClaw direction is implemented in v0.1 via the manual producer command above.
- The dispatcher/reply half (OpenClaw→Grok) is documented in docs/, not implemented.
- The bridge (`grokbot-bridge`) is a v0.2 egress dependency and is not required for v0.1.

## Adapter responsibilities

| adapter | direction | file | status |
|---|---|---|---|
| openclaw | Grok→OpenClaw | `inbox_poller.py` | **complete** (reads inbox/*.json) |
| openclaw | Grok→OpenClaw | `grok-inbox-write` | **complete** (writes inbox/*.json for poller to read) |

## Adapters

| adapter | file | description |
|---|---|---|
| openclaw | `adapters/openclaw/grok-inbox-write` | Token-authenticated writer (writes inbox/*.json for poller) |
| openclaw | `adapters/openclaw/inbox_poller.py` | Validates inbox, writes dispatch queue |

## Security

- **Token authentication** — writer requires a shared token. Wrong or missing token → `REFUSED`, exit 2.
- **Token rotation** — update `token.txt`, old token immediately refused.
- **No personal paths** — all paths use environment variables or defaults.
- **No fleet IDs** — this pack contains no bot ids from your estate.
- **No secrets in logs** — token is passed as argv[1]; never written to logs.
- **File permissions** — writer sets `chmod 0600` on envelope files.

## License

MIT — see LICENSE.

## Attribution

Phyrex (https://phyrex.net/)

## Status

**v0.1 — validated envelope protocol, file-ingress adapter.**

- `grok-inbox-write` — token-authenticated writer, writes inbox/*.json for poller to read
- `inbox_poller.py` — validates inbox/*.json, queues to dispatch/

v0.1 ships Grok→OpenClaw (writer + poller); the dispatch/reply half is documented in docs/, not implemented. The bridge is a v0.2 egress dependency.
