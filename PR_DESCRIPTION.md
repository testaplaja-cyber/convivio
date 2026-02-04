Refactor: standardize exception logging, add ResourceManager, centralize level data

Summary
- Standardized exception logging across core and systems (`exc_info=True`) to capture tracebacks.
- Added `core/resource_manager.py` and migrated UI asset loads (`ui/phone.py`, `ui/lottery.py`) to use it with safe placeholders.
- Improved save/load robustness in `save_manager.py` and `models.utils` (full tracebacks on failure).
- Removed duplicate protagonist/roommate definitions from `main.py` and canonicalized level data to `models.meta`.
- Added CI workflow `.github/workflows/ci.yml` and `README.md`.

Testing
- Headless tests: `$env:SDL_VIDEODRIVER='dummy'; $env:SDL_AUDIODRIVER='dummy'; python -m pytest -q` → all smoke tests pass (3 passed).

Files touched (high level)
- `main.py`, `models.meta`, `core/resource_manager.py`, `ui/phone.py`, `ui/lottery.py`, `save_manager.py`, `logger.py`, `.github/workflows/ci.yml`, `README.md`, `tools/test_economy_balance.py`, `CHANGELOG.md`

Notes
- `git` is not available in the execution environment here; commit/push should be done locally.
- Recommended branch name: `refactor/logging-resource-manager`.

Suggested PR body (copy into GitHub):
(Use the repository PR template; paste the summary and checklist above.)
