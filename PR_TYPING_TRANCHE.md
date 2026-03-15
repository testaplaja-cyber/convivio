# Typing Improvement: Main Tranche

## Summary

This PR tightens Python typing across the codebase, extracts TypedDict definitions, fixes missing class attributes, and refactors persistence logic into a dedicated module.

### Key Changes

- **TypedDict Extraction** (`main_types.py`): Extracted 10 TypedDict definitions for game payloads (SavePayload, LotteryPayload, BankPayload, etc.)
- **Fixed Missing Attributes**: Added `CHAR_BOB_FREQUENCY`, `CHAR_BOB_AMPLITUDE`, `tooltip_object_id` to Game class
- **Import Fix**: Replaced empty LEVELS stub with actual import from `models.meta`
- **Persistence Refactor**: Extracted `_build_save_payload()` and `_load_from_slot_data()` to `main_persistence.py` (reduced main.py by 251 lines)
- **Config Resolution**: Removed `config.py` to resolve duplicate-module conflict with `config/` package
- **Type Safety**: Conservative typing with casts, guards, and coercions for runtime safety

### Validation

- ✅ **mypy**: 0 errors on 85 source files
- ✅ **pytest**: 36/36 tests passed
- ✅ **Game Launch**: Verified successful runtime execution
- ✅ **Pre-commit**: All hooks passing (black, isort, ruff, mypy)

### Files Modified

**New Files:**
- `main_types.py` (103 lines) - TypedDict definitions
- `main_persistence.py` (133 lines) - Save/load helpers

**Modified Files:**
- `main.py` - Added missing constants, fixed imports, delegated persistence
- `.pre-commit-config.yaml` - Updated mypy exclusions
- `mypy.ini` - Updated exclude patterns
- Deleted: `config.py` (resolved module conflict)

### Commits (17 total)

Latest 6 commits:
```
04d3078 Refactor: extract persistence helpers to main_persistence.py
192b8da Refactor: Remove redundant cast, finalize typing tranche 1
c14b505 Add tooltip_object_id and finalize local fixes for game run
f52979a Add CHAR_BOB_AMPLITUDE constant
30570ab Add CHAR_BOB_FREQUENCY constant to Game class
0a23ae8 Import LEVELS from models.meta instead of empty stub
```

### Testing Instructions

```powershell
# Static type checking
python -m mypy . --ignore-missing-imports --exclude=config/__init__.py

# Unit tests
python -m pytest -q

# Game launch (manual verification)
python main.py
```

### Next Steps

- [ ] Monitor CI for environment-specific issues
- [ ] Split `main.py` further (actions, UI modules) in future PRs
- [ ] Improve typing in systems (`dialogue`, `npc`, `social`)

---

## Checklist

- [x] Code follows project conventions
- [x] mypy passes with 0 errors
- [x] All tests pass locally
- [x] Game launches and runs successfully
- [x] Pre-commit hooks applied
- [x] No breaking changes to game logic
- [x] Commits are atomic and well-documented
