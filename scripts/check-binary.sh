#!/usr/bin/env bash
# Fails if the frozen binary could hold development tools. Run inside the
# Dockerfile's pyinstaller stage, with its virtualenv on PATH.
set -euo pipefail

# PyInstaller picks up whatever is installed, so none of it may be there.
if python -c 'import pytest' 2>/dev/null; then
  echo "development dependencies are installed in the build stage" >&2
  exit 1
fi

found=$(pyi-archive_viewer -r -l "$1" |
  grep -oE "'(_pytest|pytest|mypy|mutmut|ruff|bandit|testcontainers)[.']" | sort -u || true)
if [ -n "$found" ]; then
  echo "development tools in $1: $(echo "$found" | tr -d "'." | tr '\n' ' ')" >&2
  exit 1
fi
