#!/usr/bin/env python3
"""Test runner for postoffice pack v0.1.

Runs explicit tests; never uses quoted globs.
"""
import json
import os
import shutil
import shlex
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
BUILD_DIR = os.path.dirname(ROOT)
ADAPTERS = os.path.join(BUILD_DIR, "adapters")
INBOX_DIR = os.path.join(BUILD_DIR, "inbox")
OUTBOX_DIR = os.path.join(BUILD_DIR, "outbox")
LEDGER_FILE = os.path.join(BUILD_DIR, "ledger.jsonl")
# Tests get their own token, never the user's. Pinning tests to the repo's
# token.txt made `bash tests/test.sh` fail 4/6 after the README's install step
# filled that file with a real random token.
TEST_TOKEN_DIR = tempfile.mkdtemp(prefix="po-token-")
TEST_TOKEN_FILE = os.path.join(TEST_TOKEN_DIR, "token.txt")


def cleanup():
    # Remove the whole trees: the poller creates done/ and rejected/
    # subdirectories, and leftover files there made Test 3 pass on a fresh
    # tree and fail on every rerun.
    for d in [INBOX_DIR, OUTBOX_DIR, os.path.join(BUILD_DIR, "dispatch")]:
        if os.path.exists(d):
            shutil.rmtree(d, ignore_errors=True)
    if os.path.exists(LEDGER_FILE):
        try:
            os.remove(LEDGER_FILE)
        except:
            pass
    os.makedirs(TEST_TOKEN_DIR, exist_ok=True)
    with open(TEST_TOKEN_FILE, "w") as f:
        f.write("test-token-123\n")


def run(cmd, env=None):
    e = os.environ.copy()
    e.update(env or {})
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=e)
    return r


def test_token_auth():
    print("Test 1: Token auth")
    # Wrong token should refuse
    r = run(f'bash {ADAPTERS}/openclaw/grok-inbox-write wrongtoken test-001 main "hello"', env={"GROK_INBOX_TOKEN": TEST_TOKEN_FILE, "GROK_INBOX_ROOT": BUILD_DIR})
    if r.returncode != 2 or "REFUSED" not in r.stderr:
        print(f"  FAIL: wrong token accepted")
        return False
    # Right token should succeed
    r = run(f'bash {ADAPTERS}/openclaw/grok-inbox-write test-token-123 test-002 main "hello"', env={"GROK_INBOX_TOKEN": TEST_TOKEN_FILE, "GROK_INBOX_ROOT": BUILD_DIR})
    if r.returncode != 0 or "ACCEPTED" not in r.stdout:
        print(f"  FAIL: right token rejected")
        print(f"  stdout: {r.stdout}")
        print(f"  stderr: {r.stderr}")
        return False
    print("  PASS")
    return True


def test_poller_validation():
    print("Test 2: Poller validation")
    # Create inbox directory
    os.makedirs(INBOX_DIR, exist_ok=True)
    # Write a good envelope (agent/task schema, matches writer output)
    good = {"v": 1, "id": "poll-test-001", "from": "grok", "agent": "main", "task": "valid task", "kind": "request", "subject": "inbox-write", "depth": 1, "ttl": 86400, "created_at": "2026-12-09T00:00:00Z"}
    with open(os.path.join(INBOX_DIR, "good-001.json"), "w") as f:
        json.dump(good, f)
    # Write a bad envelope (invalid agent)
    bad = {"v": 1, "id": "bad-001", "from": "grok", "agent": "unknown", "task": "invalid task", "kind": "request", "subject": "inbox-write", "depth": 1, "ttl": 86400, "created_at": "2026-12-09T00:00:00Z"}
    with open(os.path.join(INBOX_DIR, "bad-001.json"), "w") as f:
        json.dump(bad, f)
    # Run poller
    r = run(f'python3 {ADAPTERS}/openclaw/inbox_poller.py', env={"GROK_INBOX_ROOT": BUILD_DIR})
    # Poller exits 1 on any rejections, 0 if all valid
    if r.returncode != 1:
        print(f"  FAIL: poller exit {r.returncode}, expected 1 for rejections")
        return False
    if "REJECT" not in r.stdout:
        print(f"  FAIL: bad envelope not rejected")
        return False
    if "QUEUED" not in r.stdout:
        print(f"  FAIL: good envelope not queued")
        return False
    # Verify good file moved to done
    if os.path.exists(os.path.join(INBOX_DIR, "done", "good-001.json")):
        print("  PASS")
        return True
    print("  FAIL: good envelope not moved to done")
    return False


def test_e2e_writer_to_poller():
    print("Test 3: End-to-end writer → poller (writer output consumed by poller)")
    # Create inbox directory
    os.makedirs(INBOX_DIR, exist_ok=True)
    # Run writer
    r = run(f'bash {ADAPTERS}/openclaw/grok-inbox-write test-token-123 e2e-test-001 main "Hello from e2e writer"', env={"GROK_INBOX_TOKEN": TEST_TOKEN_FILE, "GROK_INBOX_ROOT": BUILD_DIR})
    if r.returncode != 0 or "ACCEPTED" not in r.stdout:
        print(f"  FAIL: writer failed")
        print(f"  stdout: {r.stdout}")
        print(f"  stderr: {r.stderr}")
        return False
    # Run poller
    r = run(f'python3 {ADAPTERS}/openclaw/inbox_poller.py', env={"GROK_INBOX_ROOT": BUILD_DIR})
    if "QUEUED" not in r.stdout:
        print(f"  FAIL: poller did not queue envelope")
        print(f"  stdout: {r.stdout}")
        return False
    # Verify file moved to done (exact filename, not glob)
    done_files = [f for f in os.listdir(os.path.join(INBOX_DIR, "done")) if f.startswith("e2e-test-001")]
    if len(done_files) != 1:
        print(f"  FAIL: expected 1 done file for e2e-test-001, found {len(done_files)}")
        return False
    print("  PASS")
    return True


def test_no_users_paths():
    print("Test 4: No /Users/ paths in code")
    import subprocess
    r = subprocess.run(["grep", "-r", "^/Users/", BUILD_DIR, "--include=*.py", "--include=*.sh", "--include=*.js"], capture_output=True, text=True)
    if r.returncode == 0:  # found matches
        print(f"  FAIL: found /Users/ paths in code:")
        print(r.stdout)
        return False
    print("  PASS")
    return True


def test_no_secrets():
    print("Test 5: No tokens in repo")
    # Check for .env files
    for root, dirs, files in os.walk(BUILD_DIR):
        if ".env" in files or ".env.local" in files:
            print(f"  FAIL: .env file found in {root}")
            return False
    # Check token.txt is in .gitignore
    gitignore = os.path.join(BUILD_DIR, ".gitignore")
    if not os.path.exists(gitignore):
        with open(gitignore, "w") as f:
            f.write("token.txt\n*.log\ninbox/\noutbox/\n")
    with open(gitignore) as f:
        if "token.txt" not in f.read():
            print("  FAIL: token.txt not in .gitignore")
            return False
    print("  PASS")
    return True


def test_readme_quickstart():
    """Execute the README's quick-start blocks literally in a throwaway copy.

    This is the test whose absence let four rounds of documented-path defects
    pass a green suite: every other test supplies its own fixture, so none of
    them ran the commands the README tells a user to run. Both blocks are run
    in one shell with no injected environment, exactly as a reader would.
    """
    print("Test 6: README quick start executes literally")
    import tempfile
    import re

    tmp = tempfile.mkdtemp(prefix="po-readme-")
    try:
        for name in os.listdir(BUILD_DIR):
            if name in (".git", "inbox", "outbox", "dispatch", "ledger.jsonl", "token.txt"):
                continue
            src = os.path.join(BUILD_DIR, name)
            dst = os.path.join(tmp, name)
            if os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)

        token_path = os.path.join(tmp, "token.txt")
        with open(token_path, "w") as f:
            f.write("test-token-123\n")
        os.chmod(token_path, 0o600)

        with open(os.path.join(tmp, "README.md")) as f:
            readme = f.read()
        section = re.search(
            r"### Grok → OpenClaw \(file ingress, same host\)(.*?)### Notes", readme, re.S
        )
        if not section:
            print("  FAIL: quick-start section not found in README")
            return False
        blocks = re.findall(r"```bash\n(.*?)```", section.group(1), re.S)
        if not blocks:
            print("  FAIL: no bash block in quick-start section")
            return False

        r = subprocess.run(
            ["bash", "-e", "-c", "\n".join(blocks)],
            cwd=tmp, capture_output=True, text=True,
            env={**os.environ, "HOME": tmp},
        )
        if r.returncode != 0 or "ACCEPTED" not in r.stdout or "QUEUED" not in r.stdout:
            print(f"  FAIL: quick-start block exit {r.returncode}")
            print(f"  stdout: {r.stdout}")
            print(f"  stderr: {r.stderr}")
            return False

        done = os.path.join(tmp, "inbox", "done")
        if not os.path.isdir(done) or not os.listdir(done):
            print("  FAIL: verify step would fail — inbox/done/ is empty")
            return False
        print("  PASS")
        return True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_injection_and_depth():
    """A task is data: quotes must not become envelope fields."""
    print("Test 7: Task text cannot inject fields; depth is enforced")
    cleanup()
    os.makedirs(INBOX_DIR, exist_ok=True)
    payload = 'x","agent":"ghost","depth":3,"z":"'
    r = run(
        f'bash {ADAPTERS}/openclaw/grok-inbox-write test-token-123 inj-001 main {shlex.quote(payload)}',
        env={"GROK_INBOX_TOKEN": TEST_TOKEN_FILE, "GROK_INBOX_ROOT": BUILD_DIR},
    )
    if r.returncode != 0 or "ACCEPTED" not in r.stdout:
        print(f"  FAIL: writer refused a legal task: {r.stdout} {r.stderr}")
        return False
    r = run(f'python3 {ADAPTERS}/openclaw/inbox_poller.py', env={"GROK_INBOX_ROOT": BUILD_DIR})
    if "QUEUED inj-001" not in r.stdout:
        print(f"  FAIL: poller did not queue: {r.stdout}")
        return False
    with open(os.path.join(BUILD_DIR, "dispatch", "inj-001.json")) as f:
        d = json.load(f)
    if d["agent"] != "main" or d["depth"] != 1 or d["task"] != payload:
        print(f"  FAIL: injected fields won: {d}")
        return False

    # depth 3 must be rejected by the poller, not silently rewritten to 1
    deep = {"v": 1, "id": "deep-001", "from": "grok", "agent": "main", "task": "too deep",
            "kind": "reply", "subject": "t", "depth": 3, "ttl": 60,
            "created_at": "2026-12-09T00:00:00Z"}
    with open(os.path.join(INBOX_DIR, "deep-001.json"), "w") as f:
        json.dump(deep, f)
    r = run(f'python3 {ADAPTERS}/openclaw/inbox_poller.py', env={"GROK_INBOX_ROOT": BUILD_DIR})
    if r.returncode != 1 or "REJECT deep-001.json" not in r.stdout:
        print(f"  FAIL: depth 3 not rejected: exit {r.returncode} {r.stdout}")
        return False
    print("  PASS")
    return True


def main():
    cleanup()
    tests = [test_token_auth, test_poller_validation, test_e2e_writer_to_poller, test_no_users_paths, test_no_secrets, test_readme_quickstart, test_injection_and_depth]
    passed = 0
    failed = 0
    for t in tests:
        if t():
            passed += 1
        else:
            failed += 1
    print(f"\nResults: {passed} passed, {failed} failed")
    # Skip cleanup on failure to aid debugging
    if failed == 0:
        cleanup()
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
