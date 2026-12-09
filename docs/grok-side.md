# Grok-side producer

This file describes the **producer** that sends envelopes from Grok Bot to OpenClaw. It is **not an adapter**; it is a manual or scripted command that Grok Bot runs locally.

## Envelope producer

A person runs this command to produce an envelope:

```bash
bash adapters/openclaw/grok-inbox-write <token> <id> <agent> <task>
```

### Setup

Requires POSIX shell and Python 3 on the host that runs the writer.

1. Clone the repo on the OpenClaw host and run the writer from the repo root
2. Generate a token: `openssl rand -hex 32 > token.txt && chmod 0600 token.txt`
3. No Grok-side permission is needed in v0.1; if a routine runs it later (v0.2), add the command to **Allow without asking** then
4. Set `GROK_INBOX_ROOT` to `$PWD` (same directory as the repo clone)

### Example

```bash
export GROK_INBOX_ROOT="$PWD"
mkdir -p "$GROK_INBOX_ROOT/inbox"
bash adapters/openclaw/grok-inbox-write "$(cat token.txt)" grok-test-001 main "Hello from Grok Bot"
```

This writes an envelope to `$GROK_INBOX_ROOT/inbox/grok-test-001-<timestamp>.json`.

## Limitations

- **No automatic Grok→OpenClaw producer in v0.1** — Grok Bot cannot run shell scripts automatically, so a person runs this command. A Grok routine that executes local commands would be v0.2 material.
- **Token must be accessible** — the token file must be readable by the process running `grok-inbox-write`.

## Next steps

A real Grok→OpenClaw producer would:
- Listen to Grok Bot conversations
- Parse `REQ <id> <agent> <task>` messages
- Call `grok-inbox-write` with the parsed values

This is v0.2 material.
