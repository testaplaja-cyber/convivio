Running tests and type checks locally (headless)

Canonical gate
- The authoritative automatic workflow is `quality-gate.yml`.
- Other workflows are kept as manual legacy jobs (`workflow_dispatch`) for troubleshooting only.

Requirements
- Python 3.11
- A virtualenv or similar
- `requirements-dev.txt` present in repository root

Linux / macOS

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
# Run mypy
mypy --config-file mypy.ini .
# Run tests headless (SDL dummy)
export SDL_VIDEODRIVER=dummy
export SDL_AUDIODRIVER=dummy
python -m pytest -q
```

Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
# Run mypy
mypy --config-file mypy.ini .
# Run tests headless (SDL dummy)
$env:SDL_VIDEODRIVER = 'dummy'
$env:SDL_AUDIODRIVER = 'dummy'
python -m pytest -q
```

One-command option (recommended)

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\validate.ps1
```

Strict mode (fails on Ruff/Mypy issues):

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\validate.ps1 -Strict
```

Linux / macOS one-command option

```bash
bash ./scripts/validate.sh
```

Strict mode:

```bash
bash ./scripts/validate.sh --strict
```

Notes
- If you run into SDL errors on Windows, install the appropriate SDL runtime or run the tests in the CI environment (the repo already contains a GitHub Actions workflow that sets `SDL_VIDEODRIVER=dummy`).
- The CI workflow also runs linters (`ruff`, `black`, `isort`) as configured in the repository.
- Style guardrails are aligned in repository config (`pyproject.toml`, `.flake8`, `setup.cfg`) to reduce local/CI drift.
