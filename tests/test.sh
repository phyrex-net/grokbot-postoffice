#!/bin/bash
# test.sh — Explicit test list (no quoted globs)

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="$(dirname "$SCRIPT_DIR")"

echo "=== PostOffice Pack v0.1 Tests ==="

# Explicit file list
python3 "$SCRIPT_DIR/test_runner.py"

# Verify no .env files
if find "$BUILD_DIR" -name ".env" -o -name ".env.local" 2>/dev/null | grep -q .; then
    echo "FAIL: .env files found"
    exit 1
fi

echo "=== All tests passed ==="
