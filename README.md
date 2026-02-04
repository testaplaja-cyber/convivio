# CONVIVIO

Lightweight local co-living simulation game.

Quick start

- Create a virtual environment with Python 3.11
- Install dependencies (project uses `pyproject.toml` / ruff for linting)

Commands

```powershell
python -m pytest -q
# Run focused smoke test
$env:SDL_VIDEODRIVER='dummy'; $env:SDL_AUDIODRIVER='dummy'; python -m pytest tests/test_theft_delivery.py -q
```

Notes

- This repo now includes a CI workflow at `.github/workflows/ci.yml` that runs `ruff` and `pytest` on push/PR.
- Many exception handlers were standardized to use structured logging (`logger.exception(..., exc_info=True)`).
- `core/resource_manager.py` centralizes image loading with safe fallbacks.

Next steps

- Centralize remaining duplicated constants into `models.meta`.
- Add a more complete requirements file or editable install via `pyproject.toml`.
