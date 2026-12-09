# PostOffice Pack v0.1 build

Date: 2026-12-09
Status: Private build, ready for Ghost scrub

## Files

- `README.md` — one promise, macOS + Grok Bot requirement, adapters table
- `LICENSE` — MIT, "Phyrex (https://phyrex.net/)"
- `SECURITY.md` — threat model, token rotation
- `CONTRIBUTING.md` — style, tests, checklist
- `docs/protocol.md` — envelope schema and rules
- `adapters/openclaw/` — grok-inbox-write, inbox_poller.py, dispatcher.js, reply_return.js
- `adapters/shell/` — file-inbox.sh, file-outbox.sh
- `examples/end-to-end.sh` — fixture traversing both adapters
- `tests/test.sh` — explicit file list (no quoted globs)
- `tests/test_runner.py` — test harness
- `VERSION` — "0.1.0"

## Rules verified

- No `/Users/` paths in code (grep verified)
- No fleet bot ids
- No Salem/Yo-Mama strings
- No `.env` files (create `.gitignore` with token.txt)
- Token authentication in `grok-inbox-write`

## Next

Ghost: scrub with `gitleaks --log-opts=--all`, canary test, clean-clone install proof.
Owl: gate the exact SHA before public push.
