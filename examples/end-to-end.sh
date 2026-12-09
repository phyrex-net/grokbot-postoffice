# End-to-end fixture — both adapters

## Prerequisites

- macOS
- Grok Bot desktop app signed in
- Local debug port enabled on `127.0.0.1:9333`
- `grokbot-bridge` installed (`npm install -g @thesetrose/grokbot-bridge@0.3.0`)
- Token file created: `openssl rand -hex 32 > token.txt && chmod 0600 token.txt`

## Run

```bash
# Setup
export GROK_INBOX_TOKEN="$PWD/token.txt"
export GROK_INBOX_DIR="$PWD/inbox"
export GROK_OUTBOX_DIR="$PWD/outbox"
export GROK_DISPATCH_DIR="$PWD/dispatch"
mkdir -p inbox outbox dispatch

# Step 1: Grok → OpenClaw (via file inbox)
echo "Step 1: Grok → OpenClaw"
bash adapters/shell/file-inbox.sh

# Step 2: Poll and dispatch
echo "Step 2: Poll and dispatch"
python3 adapters/openclaw/inbox_poller.py
node adapters/openclaw/dispatcher.js

# Step 3: OpenClaw → Grok (via token-authenticated writer)
echo "Step 3: OpenClaw → Grok"
bash adapters/openclaw/grok-inbox-write "$(cat token.txt)" reply-$(date +%s) "main" "Hello from end-to-end fixture"

# Step 4: Verify outbox
echo "Step 4: Verify outbox"
ls -la outbox/
```

## Expected output

- `inbox/*.json` created by file-inbox.sh
- `inbox/done/*.json` after poller
- `dispatch/*.json` after poller
- `outbox/*.md` created by reply_return.js
