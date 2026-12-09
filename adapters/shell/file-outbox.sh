#!/bin/sh
# file-outbox.sh — POSIX shell fixture for outbox testing (no OpenClaw)

set -e

OUTBOX_DIR="${GROK_OUTBOX_ROOT:-$HOME/grok-outbox}"
mkdir -p "$OUTBOX_DIR"

ID="test-$(date +%s%N | md5 | head -c 16)"
CONTENT="Test reply from file-outbox fixture"

cat > "$OUTBOX_DIR/${ID}.md" << EOF
---id: $ID
---status: replied
---created_at: $(date -u +%Y-%m-%dT%H:%M:%SZ)

$CONTENT
EOF

chmod 0600 "$OUTBOX_DIR/${ID}.md"
echo "OUTBOX fixture wrote: $OUTBOX_DIR/${ID}.md"
