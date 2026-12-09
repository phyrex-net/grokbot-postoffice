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
MAX_DEPTH = 2


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def validate(p):
    """Return (id, agent, task, depth, ttl) or raise ValueError.

    Every field the protocol marks required is checked here; `depth` and
    `ttl` used to be documented rules the poller ignored and hardcoded.
    """
    if not isinstance(p, dict):
        raise ValueError("not a JSON object")
    if p.get("v") != 1:
        raise ValueError("unsupported v")
    rid = p.get("id")
    if not isinstance(rid, str) or not ID_RE.match(rid):
        raise ValueError("invalid id")
    agent = p.get("agent")
    if agent not in AGENT_ALLOWLIST:
        raise ValueError("agent not in allowlist")
    task = p.get("task")
    if not isinstance(task, str) or not (0 < len(task) <= MAX_TASK):
        raise ValueError("invalid task")
    depth = p.get("depth")
    if isinstance(depth, bool) or not isinstance(depth, int) or not (0 <= depth <= MAX_DEPTH):
        raise ValueError("depth must be an integer 0..2")
    ttl = p.get("ttl")
    if isinstance(ttl, bool) or not isinstance(ttl, int) or ttl <= 0:
        raise ValueError("ttl must be a positive integer")
    if p.get("kind") not in ("request", "reply", "note"):
        raise ValueError("invalid kind")
    for field in ("from", "subject", "created_at"):
        if not isinstance(p.get(field), str) or not p.get(field):
            raise ValueError(f"missing {field}")
    return rid, agent, task, depth, ttl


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
            rid, agent, task, depth, ttl = validate(p)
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
            "id": rid, "origin": "grok-local", "agent": agent, "depth": depth,
            "ttl": ttl, "status": "pending", "created_at": now(),
        }
        # Queue first, ledger second. The old order marked the id as seen
        # before the work item existed, so a crash in between lost the message
        # permanently: retry saw a duplicate in the ledger and skipped.
        dispatch = os.path.join(QUEUE, f"{rid}.json")
        tmp = dispatch + ".tmp"
        with open(tmp, "w") as f:
            json.dump({**entry, "task": task, "attempts": 0}, f, indent=1)
        os.chmod(tmp, 0o600)
        os.replace(tmp, dispatch)
        with open(LEDGER, "a") as f:
            f.write(json.dumps(entry) + "\n")
        os.chmod(LEDGER, 0o600)
        shutil.move(path, os.path.join(DONE, name))
        known.add(rid)
        n += 1
        print(f"QUEUED {rid} -> {agent}")
    print(f"inbox poll done: {n} new, {failed} rejected")
    return 1 if failed > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
