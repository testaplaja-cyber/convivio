from __future__ import annotations

from main import Game


class _DispatchProbe:
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.fallback_called = False
        self.active_npc_dialogue = None

    def _resolve_phone_and_lottery_actions(self, _action: str, _data: object | None) -> bool:
        self.calls.append("phone_lottery")
        return False

    def _resolve_item_and_context_actions(self, _action: str, _data: object | None) -> bool:
        self.calls.append("item_context")
        return False

    def _resolve_media_actions(self, _action: str, _data: object | None) -> bool:
        self.calls.append("media")
        return False

    def _resolve_phone_persistence_actions(self, _action: str, _data: object | None) -> bool:
        self.calls.append("phone_persistence")
        return False

    def _resolve_cooking_core_actions(self, _action: str, _data: object | None) -> bool:
        self.calls.append("cooking_core")
        return False

    def _resolve_cooking_fridge_actions(self, _action: str, _data: object | None) -> bool:
        self.calls.append("cooking_fridge")
        return False

    def _resolve_hygiene_actions(self, _action: str, _data: object | None) -> bool:
        self.calls.append("hygiene")
        return False

    def _resolve_rest_and_sleep_actions(self, _action: str, _data: object | None) -> bool:
        self.calls.append("rest_sleep")
        return False

    def _resolve_delivery_storage_actions(self, _action: str, _data: object | None) -> bool:
        self.calls.append("delivery_storage")
        return False

    def _resolve_outdoor_misc_actions(self, _action: str, _data: object | None) -> bool:
        self.calls.append("outdoor_misc")
        return False

    def say_fede(self, _msg: str) -> None:
        self.fallback_called = True


def test_dispatch_stops_after_first_true_delegate() -> None:
    probe = _DispatchProbe()

    def _phone_true(_action: str, _data: object | None) -> bool:
        probe.calls.append("phone_lottery")
        return True

    probe._resolve_phone_and_lottery_actions = _phone_true  # type: ignore[method-assign]

    Game._resolve_action(probe, "PHONE_ORDER_MENU", None)

    assert probe.calls == ["phone_lottery"]
    assert probe.fallback_called is False


def test_dispatch_reaches_fallback_in_expected_order() -> None:
    probe = _DispatchProbe()

    Game._resolve_action(probe, "UNKNOWN_ACTION", None)

    assert probe.calls == [
        "phone_lottery",
        "item_context",
        "media",
        "phone_persistence",
        "cooking_core",
        "cooking_fridge",
        "hygiene",
        "rest_sleep",
        "delivery_storage",
        "outdoor_misc",
    ]
    assert probe.fallback_called is True


def test_dispatch_stops_on_cooking_fridge_delegate() -> None:
    probe = _DispatchProbe()

    def _cooking_fridge_true(_action: str, _data: object | None) -> bool:
        probe.calls.append("cooking_fridge")
        return True

    probe._resolve_cooking_fridge_actions = _cooking_fridge_true  # type: ignore[method-assign]

    Game._resolve_action(probe, "FRIDGE_MENU_EAT", None)

    assert probe.calls == [
        "phone_lottery",
        "item_context",
        "media",
        "phone_persistence",
        "cooking_core",
        "cooking_fridge",
    ]
    assert probe.fallback_called is False


def test_dispatch_stops_on_delivery_storage_delegate() -> None:
    probe = _DispatchProbe()

    def _delivery_storage_true(_action: str, _data: object | None) -> bool:
        probe.calls.append("delivery_storage")
        return True

    probe._resolve_delivery_storage_actions = _delivery_storage_true  # type: ignore[method-assign]

    Game._resolve_action(probe, "DELIVERY_PICKUP", None)

    assert probe.calls == [
        "phone_lottery",
        "item_context",
        "media",
        "phone_persistence",
        "cooking_core",
        "cooking_fridge",
        "hygiene",
        "rest_sleep",
        "delivery_storage",
    ]
    assert probe.fallback_called is False


def test_dispatch_stops_on_outdoor_misc_delegate() -> None:
    probe = _DispatchProbe()

    def _outdoor_misc_true(_action: str, _data: object | None) -> bool:
        probe.calls.append("outdoor_misc")
        return True

    probe._resolve_outdoor_misc_actions = _outdoor_misc_true  # type: ignore[method-assign]

    Game._resolve_action(probe, "EXIT_DOOR", None)

    assert probe.calls == [
        "phone_lottery",
        "item_context",
        "media",
        "phone_persistence",
        "cooking_core",
        "cooking_fridge",
        "hygiene",
        "rest_sleep",
        "delivery_storage",
        "outdoor_misc",
    ]
    assert probe.fallback_called is False


def test_dispatch_normalizes_action_to_uppercase_before_resolvers() -> None:
    probe = _DispatchProbe()
    seen_actions: list[str] = []

    def _phone_capture(action: str, _data: object | None) -> bool:
        seen_actions.append(action)
        return True

    probe._resolve_phone_and_lottery_actions = _phone_capture  # type: ignore[method-assign]

    Game._resolve_action(probe, "phone_order_menu", None)

    assert seen_actions == ["PHONE_ORDER_MENU"]
