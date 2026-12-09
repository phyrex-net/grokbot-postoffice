#!/bin/sh
# End-to-end example for v0.1: Grok → OpenClaw, single host.
#
# Run from the repo root after creating token.txt (see README, Installation).
# This is the same path the test suite executes from the README.
set -e

: "${GROK_INBOX_ROOT:=$PWD}"
export GROK_INBOX_ROOT
export GROK_INBOX_TOKEN="${GROK_INBOX_TOKEN:-$GROK_INBOX_ROOT/token.txt}"

if [ ! -f "$GROK_INBOX_TOKEN" ]; then
    echo "missing token file: $GROK_INBOX_TOKEN" >&2
    exit 2
fi

mkdir -p "$GROK_INBOX_ROOT/inbox"

bash adapters/openclaw/grok-inbox-write \
    "$(cat "$GROK_INBOX_TOKEN")" \
    "example-$(date +%s)" \
    main \
    "Hello from the end-to-end example"

python3 adapters/openclaw/inbox_poller.py
ls "$GROK_INBOX_ROOT/inbox/done/"
