#!/usr/bin/env bash
set -euo pipefail

# Restores and SHA-256 verifies all 79 original Pixel Camera 11.3.038 APKs
# from the GitHub Release `stock-v11.3.038` into ./splits/ (or --out-dir).

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec python3 "$REPO_ROOT/scripts/fetch_splits.py" "$@"
