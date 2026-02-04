# Intent API

This document describes the Intent API used by the core `systems` and `intent_router`.

- Each System exposes `update_all(game, dt_game_minutes) -> list[Intent]`.
- The `Intent` object is a lightweight data structure (prefer dataclass) with:
  - `actor`: str
  - `action`: str
  - `payload`: dict | Any

Router contract:
- `intent_router.apply_batch(intents: list[Intent]) -> None` applies effects to `game` state.

Examples and best practices:
- Keep Intents small and serializable.
- Prefer unit tests for each System producing Intents.
