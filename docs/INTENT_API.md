# Intent API

This document describes the runtime contract between systems, intent routing,
and legacy action dispatch.

## Core Contract

- Systems emit intents through `update(...) -> list[Intent]` style APIs.
- `Intent` is the transport unit for gameplay effects and should remain
  lightweight and serializable.
- `core/intent_router.py` consumes intents and applies state mutations.

At runtime, two compatible layers coexist:

- Canonical layer: enum-aligned `IntentType` values.
- Compatibility layer: legacy action strings still present in historical flows.

## Intent Shape

Expected fields for emitted intents:

- `intent_type`: canonical intent/action name (prefer `IntentType`).
- `payload`: optional data needed by handlers.
- `source`: system origin (for tracing and debugging).

Guidelines:

- Keep payloads minimal and explicit.
- Prefer primitive payload values (str/int/float/bool/list/dict).
- Avoid embedding heavy mutable objects unless required by current handlers.

## Alias Strategy (Single Source of Truth)

All action alias compatibility must be centralized in [models/intents.py](../models/intents.py):

- Intent aliases: `intent_aliases(...)`
- Action aliases: `action_aliases(...)`

Rules:

- New compatibility mappings go only in alias helpers.
- Resolver code in [main.py](../main.py) should use alias membership checks instead of duplicating
  string-equality branches.
- When legacy paths are removed, delete aliases from the same central tables.

## Dispatch Flow

High-level flow:

1. Systems update and emit intents.
2. `IntentRouter` applies canonical intent effects.
3. `Game._resolve_action(...)` handles action-driven UI/gameplay paths.
4. Resolver chain in [main.py](../main.py) short-circuits on first matching domain resolver.

Main resolver domains currently include:

- phone and lottery
- media/tv/news
- item/context interaction
- hygiene
- rest/sleep
- persistence/phone saves
- cooking/fridge
- delivery/storage
- outdoor/misc

## Hardening Expectations

- Treat all incoming `data` payload values as untrusted.
- Numeric payloads must use guarded conversion (best-effort parse + safe return).
- Invalid payloads should not crash gameplay loops.
- Invalid indexes should return user-safe behavior (message/no-op) without exceptions.

## Validation Commands

Run after intent/dispatch changes:

- `python test_final_validation.py`
- `python -m pytest -q`
- `python -m pytest -q tests/test_events_system_intents.py`

When touching cooking/fridge or core wiring:

- `python -m pytest -q tests/test_cooking_system.py tests/test_integration_delivery.py`

## Best Practices

- Prefer small, incremental alias migrations with tests.
- Add tests for both canonical and legacy action paths.
- Keep intent router and resolver responsibilities separated:
  - router: canonical state transitions
  - resolver chain: action/UI interaction routing
