#!/usr/bin/env bash
set -euo pipefail

echo "Running ruff, bandit, safety"
ruff check . || true
bandit -r . -lll || true
safety check || true
