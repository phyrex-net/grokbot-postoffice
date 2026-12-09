#!/bin/sh
# file-inbox.sh — POSIX shell fixture for inbox testing (no OpenClaw)

# Token comparison uses simple string equality; not constant-time.
# File uses timestamped naming (`${ID}-${TIMESTAMP}.json`) to avoid collisions; this is TOCTOU-racy.

set -e

INBOX_DIR="${GROK_INBOX_ROOT:-$HOME/grok-inbox}/inbox"
mkdir -p "$INBOX_DIR"

ID="test-$(date +%s%N | md5 | head -c 16)"
AGENT="main"
TASK="Hello from file-inbox fixture"

cat > "$INBOX_DIR/${ID}.json" << EOF
{"v":1,"id":"$ID","from":"shell-fixture","agent":"main","task":"Hello from file-inbox fixture","kind":"request","subject":"test","depth":1,"ttl":86400,"created_at":"$(date -u +%Y-%m-%dT%H:%M:%SZ)"}
EOF

chmod 0600 "$INBOX_DIR/${ID}.json"
echo "INBOX fixture wrote: $INBOX_DIR/${ID}.json"
