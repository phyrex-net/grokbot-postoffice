# Security

This pack provides a validated, token-authenticated post office between Grok Bot and a harness with a file-ingress adapter (the shell and OpenClaw adapters ship in v0.1).

## Threat model

- **Validated, token-authenticated** — Envelopes are validated by the poller; the token authenticates the writer, not the human. Any process that can read the token can send. Token is passed as argv[1]; it appears in the host process list and is visible to the operator.
- **Confidentiality via file modes** — Envelopes are plain JSON; the token is not a confidentiality mechanism. File modes `0600` on inbox/outbox/ledger/dispatch provide confidentiality, not the token.
- **Idempotency via poller** — The poller deduplicates by `id`; the writer will accept the same `id` under a new timestamp. This is a poller property, not a protocol rule.
- **Timestamps present** — Both writers emit `created_at`; there are no nonces beyond `id`.
- **Source not verified** — Both writers hardcode the `from` field (`"grok"`, `"shell-fixture"`). The token authenticates knowledge of the shared secret, not identity.

## Token rotation

1. Generate a new token: `openssl rand -hex 32 > token_new.txt && chmod 0600 token_new.txt`
2. Copy `token_new.txt` to all writer installations
3. Verify new token works
4. Delete old `token.txt`

Old tokens are immediately refused.

## Local file permissions

- Writer token: **should be** `0600`; the writer does not enforce file permissions.
- Inbox/outbox files: `0600` (writer/fixture enforce)
- Dispatch/ledger files: `0600` (poller enforces)

## Known limits

- v0.1 is **file ingress, not HTTP**. An HTTP adapter with TLS and stronger auth is v0.2.
- The bridge depends on the Grok Bot desktop app being open and signed in on macOS. The bridge launches the app with a local CDP port; there is no external API.
- The `grokbot-bridge` binary is an external dependency pinned to `b905584e`; its license is MIT.

## Reporting security issues

Open an issue. Do not email tokens or sensitive paths.
