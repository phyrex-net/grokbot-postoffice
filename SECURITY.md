# Security

This pack provides a validated, token-authenticated post office (manual producer in v0.1) between Grok Bot and a harness with a file-ingress adapter.

## Threat model

- **Validated, token-authenticated** — Envelopes are validated by the poller; the token authenticates the writer, not the human. Any process that can read the token can send. Token is passed as argv[1]; it appears in the host process list and is visible to the operator.
- **Confidentiality via file modes** — Envelopes are plain JSON; the token is not a confidentiality mechanism. The envelope file, the ledger and each dispatch file are `chmod 0600` immediately after creation; the window between creation and the chmod follows the ambient umask. Directories are left at the ambient umask. Those file modes provide confidentiality, not the token.
- **Idempotency via poller** — The poller deduplicates by `id`; the writer will accept the same `id` under a new timestamp. This is a poller property, not a protocol rule.
- **Timestamps present** — The writer emits `created_at`; there are no nonces beyond `id`.
- **Source not verified** — The writer hardcodes the `from` field (`"grok"`). The token authenticates knowledge of the shared secret, not identity.

## Token rotation

1. Generate a new token: `openssl rand -hex 32 > token_new.txt && chmod 0600 token_new.txt`
2. Copy `token_new.txt` to all writer installations
3. Verify new token works
4. Delete old `token.txt`

Old tokens are immediately refused.

## Local file permissions

- Writer token: `0600` — you create it; the writer compares it but does not change its mode.
- Envelope files written by the writer, the ledger, and each dispatch file: `0600`. Inbox files from other sources keep their own mode; directories follow the ambient umask.

## Known limits

- v0.1 is **file ingress, not HTTP**. An HTTP adapter with TLS and stronger auth is v0.2.
- The bridge (`grokbot-bridge`) is a v0.2 egress dependency and is not required for v0.1.
- POSIX shell and Python 3 are the only runtime requirements.

## Reporting security issues

Open an issue. Do not email tokens or sensitive paths.
