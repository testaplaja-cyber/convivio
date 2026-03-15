#!/usr/bin/env bash
set -euo pipefail

STRICT=0
if [[ "${1:-}" == "--strict" ]]; then
  STRICT=1
fi

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PYTHON_EXE=".venv/bin/python"
if [[ ! -x "$PYTHON_EXE" ]]; then
  PYTHON_EXE="python"
fi

echo "[validate] Using Python: $PYTHON_EXE"

# Keep tests deterministic in headless environments.
export SDL_VIDEODRIVER=dummy
export SDL_AUDIODRIVER=dummy
export PYGAME_HIDE_SUPPORT_PROMPT=1

echo "[validate] Installing/updating dev dependencies..."
"$PYTHON_EXE" -m pip install --upgrade pip
"$PYTHON_EXE" -m pip install -r requirements-dev.txt

echo "[validate] Running final validation..."
"$PYTHON_EXE" test_final_validation.py

echo "[validate] Running pytest suite..."
"$PYTHON_EXE" -m pytest -q

echo "[validate] Running Ruff..."
if ! "$PYTHON_EXE" -m ruff check .; then
  if [[ "$STRICT" -eq 1 ]]; then
    exit 1
  fi
  echo "[validate] Ruff reported issues (non-blocking in default mode)."
fi

echo "[validate] Running mypy..."
if ! "$PYTHON_EXE" -m mypy --config-file mypy.ini .; then
  if [[ "$STRICT" -eq 1 ]]; then
    exit 1
  fi
  echo "[validate] Mypy reported issues (non-blocking in default mode)."
fi

echo "[validate] All checks passed."
