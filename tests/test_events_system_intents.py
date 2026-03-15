"""Tests for EventsSystem intent dispatch compatibility and enum alignment."""

from types import SimpleNamespace
from typing import Any, cast

from models import Intent, IntentType
from systems.events import EventsSystem


class FakeNewsHandler:
    def __init__(self) -> None:
        self.generated_days: list[int] = []
        self.menu_calls = 0

    def generate_daily_news(self, day: int) -> None:
        self.generated_days.append(day)

    def show_news_menu(self) -> None:
        self.menu_calls += 1


class FakeLotteryHandler:
    def __init__(self) -> None:
        self.start_calls = 0
        self.buy_calls = 0
        self.stats_calls = 0
        self.draw_checks = 0

    def lottery_menu(self) -> None:
        return None

    def lottery_start_selection(self) -> None:
        self.start_calls += 1

    def lottery_buy(self) -> tuple[bool, str]:
        self.buy_calls += 1
        return True, "ok"

    def check_draw_time(self) -> bool:
        self.draw_checks += 1
        return True

    def open_lottery_stats(self) -> None:
        self.stats_calls += 1

    def lottery_generate_random(self) -> None:
        return None


class FakeGame:
    def __init__(self) -> None:
        self.time = SimpleNamespace(day=3)
        self.lottery = SimpleNamespace(numbers=[])
        self.news_handler = FakeNewsHandler()
        self.lottery_handler = FakeLotteryHandler()


class _LegacyIntentType:
    def __init__(self, name: str, value: str | None = None) -> None:
        self.name = name
        self.value = value or name.lower()


def _legacy_intent(
    name: str,
    payload: dict[str, object] | None = None,
) -> Intent:
    intent = Intent(
        intent_type=IntentType.NEWS_ARTICLE_GENERATED,
        payload=payload or {},
    )
    cast(Any, intent).intent_type = _LegacyIntentType(name)
    return intent


def test_news_article_generated_is_accepted() -> None:
    game = FakeGame()
    system = EventsSystem(cast(Any, game))

    intent = Intent(intent_type=IntentType.NEWS_ARTICLE_GENERATED)
    assert system.handle_news_intent(intent) is True


def test_lottery_start_selection_uses_enum_dispatch() -> None:
    game = FakeGame()
    system = EventsSystem(cast(Any, game))

    intent = Intent(intent_type=IntentType.LOTTERY_START_SELECTION)
    assert system.handle_lottery_intent(intent) is True
    assert game.lottery_handler.start_calls == 1


def test_lottery_buy_ticket_uses_enum_dispatch() -> None:
    game = FakeGame()
    system = EventsSystem(cast(Any, game))

    intent = Intent(intent_type=IntentType.LOTTERY_BUY_TICKET)
    assert system.handle_lottery_intent(intent) is True
    assert game.lottery_handler.buy_calls == 1


def test_lottery_draw_uses_enum_dispatch() -> None:
    game = FakeGame()
    system = EventsSystem(cast(Any, game))

    intent = Intent(intent_type=IntentType.LOTTERY_DRAW)
    assert system.handle_lottery_intent(intent) is True
    assert game.lottery_handler.draw_checks == 1


def test_lottery_view_stats_uses_enum_dispatch() -> None:
    game = FakeGame()
    system = EventsSystem(cast(Any, game))

    intent = Intent(intent_type=IntentType.LOTTERY_VIEW_STATS)
    assert system.handle_lottery_intent(intent) is True
    assert game.lottery_handler.stats_calls == 1


def test_news_show_menu_legacy_alias_dispatch() -> None:
    game = FakeGame()
    system = EventsSystem(cast(Any, game))

    intent = _legacy_intent("NEWS_SHOW_MENU")
    assert system.handle_news_intent(intent) is True
    assert game.news_handler.menu_calls == 1


def test_lottery_buy_legacy_alias_dispatch() -> None:
    game = FakeGame()
    system = EventsSystem(cast(Any, game))

    intent = _legacy_intent("LOTTERY_BUY")
    assert system.handle_lottery_intent(intent) is True
    assert game.lottery_handler.buy_calls == 1


def test_lottery_check_draw_legacy_alias_dispatch() -> None:
    game = FakeGame()
    system = EventsSystem(cast(Any, game))

    intent = _legacy_intent("LOTTERY_CHECK_DRAW")
    assert system.handle_lottery_intent(intent) is True
    assert game.lottery_handler.draw_checks == 1
