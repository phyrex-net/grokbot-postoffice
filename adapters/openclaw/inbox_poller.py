#!/usr/bin/env python3
"""Inbox poller — Grok-local ingress → dispatch queue.

Reads inbox/*.json files written by grok-inbox-write, validates them, appends to the ledger and writes a dispatch file. It never sends anything and never calls the bridge.

State:  none (files are the state)
Ledger: ledger.jsonl
Queue:  dispatch/<id>.json
Done:   inbox/done/
"""
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone

ROOT = os.environ.get("GROK_INBOX_ROOT", os.path.dirname(os.path.abspath(__file__)))
INBOX = os.path.join(ROOT, "inbox")
DONE = os.path.join(INBOX, "done")
QUEUE = os.path.join(ROOT, "dispatch")
LEDGER = os.path.join(ROOT, "ledger.jsonl")
AGENT_ALLOWLIST = {"main"}
ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
MAX_TASK = 500


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def main() -> int:
    os.makedirs(DONE, exist_ok=True)
    os.makedirs(QUEUE, exist_ok=True)
    known = set()
    if os.path.exists(LEDGER):
        with open(LEDGER) as f:
            for line in f:
                try:
                    known.add(json.loads(line)["id"])
                except Exception:
                    pass
    n = 0
    failed = 0
    for name in sorted(os.listdir(INBOX)):
        if not name.endswith(".json"):
            continue
        path = os.path.join(INBOX, name)
        try:
            with open(path) as f:
                p = json.load(f)
            rid, agent, task = p["id"], p["agent"], p["task"]
            assert ID_RE.match(rid)
            assert isinstance(task, str) and 0 < len(task) <= MAX_TASK
            assert agent in AGENT_ALLOWLIST
        except Exception as e:
            os.makedirs(os.path.join(INBOX, "rejected"), exist_ok=True)
            shutil.move(path, os.path.join(INBOX, "rejected", name))
            print(f"REJECT {name}: {e}")
            failed += 1
            continue
        if rid in known:
            shutil.move(path, os.path.join(DONE, name))
            print(f"SKIP {rid}: duplicate")
            continue
        entry = {
            "id": rid, "origin": "grok-local", "agent": agent, "depth": 1,
            "ttl": 86400, "status": "pending", "created_at": now(),
        }
        with open(LEDGER, "a") as f:
            f.write(json.dumps(entry) + "\n")
        os.chmod(LEDGER, 0o600)
        with open(os.path.join(QUEUE, f"{rid}.json"), "w") as f:
            json.dump({**entry, "task": task, "attempts": 0}, f, indent=1)
        os.chmod(os.path.join(QUEUE, f"{rid}.json"), 0o600)
        shutil.move(path, os.path.join(DONE, name))
        known.add(rid)
        n += 1
        print(f"QUEUED {rid} -> {agent}")
    print(f"inbox poll done: {n} new, {failed} rejected")
    return 1 if failed > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
