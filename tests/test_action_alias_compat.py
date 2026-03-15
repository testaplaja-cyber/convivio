from __future__ import annotations

from main import Game


class _LotteryHandlerProbe:
    def __init__(self) -> None:
        self.buy_calls = 0
        self.stats_calls = 0
        self.menu_calls = 0
        self.draw_calls = 0
        self.tv_lotto_calls = 0

    def lottery_buy(self) -> tuple[bool, str]:
        self.buy_calls += 1
        return True, "ok"

    def open_lottery_stats(self) -> None:
        self.stats_calls += 1

    def lottery_menu(self) -> None:
        self.menu_calls += 1

    def check_draw_time(self) -> bool:
        self.draw_calls += 1
        return True

    def show_tv_lotto_channel(self) -> None:
        self.tv_lotto_calls += 1


class _MenuHandlerProbe:
    def __init__(self) -> None:
        self.news_menu_calls = 0
        self.news_viewer_calls: list[str] = []
        self.affari_tuoi_calls = 0
        self.phone_saves_calls = 0
        self.phone_bank_calls = 0

    def show_news_menu(self) -> None:
        self.news_menu_calls += 1

    def show_news_viewer(self, news_type: str) -> None:
        self.news_viewer_calls.append(news_type)

    def show_affari_tuoi_channel(self) -> None:
        self.affari_tuoi_calls += 1

    def open_phone_saves(self) -> None:
        self.phone_saves_calls += 1

    def open_phone_bank(self) -> None:
        self.phone_bank_calls += 1


class _DialogueProbe:
    def __init__(self) -> None:
        self.close_calls = 0

    def close(self) -> None:
        self.close_calls += 1


class _DeliverySystemProbe:
    def __init__(self) -> None:
        self.delivery_order_calls: list[str] = []
        self.spesa_start_calls = 0

    def start_delivery(self, selection: str) -> None:
        self.delivery_order_calls.append(selection)

    def start_spesa_delivery(self) -> None:
        self.spesa_start_calls += 1


class _ActionAliasProbe:
    def __init__(self) -> None:
        self.lottery_handler = _LotteryHandlerProbe()
        self.menu_handler = _MenuHandlerProbe()
        self.dialogue = _DialogueProbe()
        self.delivery_system = _DeliverySystemProbe()
        self.show_recipes_calls = 0
        self.recipe_selection_calls: list[str] = []
        self.cook_pan_item_calls: list[str] = []
        self.open_phone_calls = 0
        self.pending_owners: list[str] = []

    def show_recipes_menu(self) -> None:
        self.show_recipes_calls += 1

    def select_recipe_ingredients(self, recipe_name: str) -> None:
        self.recipe_selection_calls.append(recipe_name)

    def _cook_pan_item(self, ingredient_name: str) -> None:
        self.cook_pan_item_calls.append(ingredient_name)

    def open_phone(self) -> None:
        self.open_phone_calls += 1

    def attempt_steal_from_pending(self, owner: str) -> None:
        self.pending_owners.append(owner)


class _NeedsProbe:
    class _NeedsState:
        def __init__(self) -> None:
            self.bathroom_today = 0.75

        def bathroom_level(self) -> float:
            return 0.8

    class _FedeState:
        def __init__(self) -> None:
            self.needs = _NeedsProbe._NeedsState()
            self.frustrazione_delta = 0.0

        def add_frustrazione(self, delta: float) -> None:
            self.frustrazione_delta += delta

    def __init__(self) -> None:
        self.dialogue = _DialogueProbe()
        self.fede = _NeedsProbe._FedeState()
        self.messages: list[str] = []

    def say_fede(self, text: str) -> None:
        self.messages.append(text)


class _SleepProbe:
    class _NeedsState:
        def __init__(self) -> None:
            self.meals_today = 1.0
            self.sleep_today_hours = 1.0
            self.frustrazione = 0.0

    class _FedeState:
        def __init__(self) -> None:
            self.needs = _SleepProbe._NeedsState()
            self.sleep_calls: list[int] = []
            self.frustrazione_delta = 0.0

        def add_sleep(self, hours: int) -> None:
            self.sleep_calls.append(hours)

        def add_frustrazione(self, delta: float) -> None:
            self.frustrazione_delta += delta

        def voice(self, text: str) -> str:
            return text

    class _NeedsSystem:
        def __init__(self) -> None:
            self.update_calls: list[float] = []

        def update_needs(self, value: float) -> None:
            self.update_calls.append(value)

    class _TimeState:
        def __init__(self) -> None:
            self.day = 0
            self.minutes = 100
            self.last_forced_event_at_game_min = 0

    class _DeliverySystem:
        def __init__(self) -> None:
            self.miss_calls = 0

        def miss_delivery_due_to_sleep(self) -> None:
            self.miss_calls += 1

    class _RareState:
        def seen(self, _key: str) -> bool:
            return False

        def mark(self, _key: str) -> None:
            pass

    def __init__(self) -> None:
        self.dialogue = _DialogueProbe()
        self.fede = _SleepProbe._FedeState()
        self.needs_system = _SleepProbe._NeedsSystem()
        self.time = _SleepProbe._TimeState()
        self.delivery_system = _SleepProbe._DeliverySystem()
        self.rare = _SleepProbe._RareState()
        self.popups: list[tuple[str, list[str]]] = []
        self.lottery_windows: list[tuple[int, int, int, int]] = []

    def _show_day_summary(self) -> None:
        pass

    def _process_lottery_draws_between(
        self, start_day: int, start_minutes: int, end_day: int, end_minutes: int
    ) -> None:
        self.lottery_windows.append((start_day, start_minutes, end_day, end_minutes))

    def _save_game(self, _slot: int) -> None:
        pass

    def queue_popup(self, title: str, lines: list[str]) -> None:
        self.popups.append((title, lines))


class _OutdoorProbe:
    class _Membership:
        def __init__(self) -> None:
            self.is_active = False

    class _GymSystem:
        def __init__(self) -> None:
            self.membership = _OutdoorProbe._Membership()

    class _FedeState:
        def voice(self, text: str) -> str:
            return text

    def __init__(self) -> None:
        self.gym_system = _OutdoorProbe._GymSystem()
        self.fede = _OutdoorProbe._FedeState()
        self.say_calls: list[tuple[str, list[str], list[object]]] = []

    def say(self, title: str, lines: list[str], choices: list[object]) -> None:
        self.say_calls.append((title, lines, choices))


class _HouseCleanProbe:
    class _HouseState:
        def __init__(self) -> None:
            self.clean_calls = 0

        def table_state(self) -> str:
            return "DIRTY"

        def clean_table(self) -> None:
            self.clean_calls += 1

    class _FedeState:
        def __init__(self) -> None:
            self.frustrazione_delta = 0.0

        def add_frustrazione(self, delta: float) -> None:
            self.frustrazione_delta += delta

    def __init__(self) -> None:
        self.house = _HouseCleanProbe._HouseState()
        self.fede = _HouseCleanProbe._FedeState()
        self.messages: list[str] = []

    def say_fede(self, text: str) -> None:
        self.messages.append(text)


def test_lottery_buy_ticket_alias_routes_to_buy() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_phone_and_lottery_actions(probe, "LOTTERY_BUY_TICKET", None)

    assert handled is True
    assert probe.lottery_handler.buy_calls == 1


def test_lottery_view_stats_alias_routes_to_stats() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_phone_and_lottery_actions(probe, "LOTTERY_VIEW_STATS", None)

    assert handled is True
    assert probe.lottery_handler.stats_calls == 1


def test_news_show_menu_alias_routes_to_news_menu() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_media_actions(probe, "NEWS_SHOW_MENU", None)

    assert handled is True
    assert probe.menu_handler.news_menu_calls == 1


def test_lottery_show_menu_alias_routes_to_menu() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_phone_and_lottery_actions(probe, "LOTTERY_SHOW_MENU", None)

    assert handled is True
    assert probe.lottery_handler.menu_calls == 1


def test_lottery_check_draw_alias_routes_to_draw() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_phone_and_lottery_actions(probe, "LOTTERY_CHECK_DRAW", None)

    assert handled is True
    assert probe.lottery_handler.draw_calls == 1


def test_news_show_sports_alias_routes_to_news_viewer() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_media_actions(probe, "NEWS_SHOW_SPORTS", None)

    assert handled is True
    assert probe.menu_handler.news_viewer_calls == ["sports"]


def test_news_show_general_alias_routes_to_news_viewer() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_media_actions(probe, "NEWS_SHOW_GENERAL", None)

    assert handled is True
    assert probe.menu_handler.news_viewer_calls == ["general"]


def test_tv_watch_lotto_alias_routes_to_tv_lotto_channel() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_media_actions(probe, "TV_WATCH_LOTTO", None)

    assert handled is True
    assert probe.lottery_handler.tv_lotto_calls == 1


def test_tv_watch_affari_tuoi_alias_routes_to_tv_channel() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_media_actions(probe, "TV_WATCH_AFFARI_TUOI", None)

    assert handled is True
    assert probe.menu_handler.affari_tuoi_calls == 1


def test_tv_watch_news_alias_routes_to_news_menu() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_media_actions(probe, "TV_WATCH_NEWS", None)

    assert handled is True
    assert probe.dialogue.close_calls == 1
    assert probe.menu_handler.news_menu_calls == 1


def test_delivery_order_alias_routes_to_phone_order_action() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_phone_and_lottery_actions(probe, "DELIVERY_ORDER", "pizza")

    assert handled is True
    assert probe.dialogue.close_calls == 1
    assert probe.delivery_system.delivery_order_calls == ["pizza"]


def test_delivery_spesa_start_alias_routes_to_checkout_action() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_phone_and_lottery_actions(probe, "DELIVERY_SPESA_START", None)

    assert handled is True
    assert probe.delivery_system.spesa_start_calls == 1


def test_cooking_view_recipes_alias_routes_to_show_recipes() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_cooking_fridge_actions(probe, "COOKING_VIEW_RECIPES", None)

    assert handled is True
    assert probe.show_recipes_calls == 1


def test_cooking_cook_recipe_alias_routes_to_recipe_selector() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_cooking_fridge_actions(probe, "COOKING_COOK_RECIPE", "Pasta")

    assert handled is True
    assert probe.recipe_selection_calls == ["Pasta"]


def test_cooking_cook_pan_item_alias_routes_to_pan_start() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_cooking_fridge_actions(probe, "COOKING_COOK_PAN_ITEM", "Pollo")

    assert handled is True
    assert probe.dialogue.close_calls == 1
    assert probe.cook_pan_item_calls == ["Pollo"]


def test_phone_open_alias_routes_to_open_phone_action() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_phone_and_lottery_actions(probe, "PHONE_OPEN", None)

    assert handled is True
    assert probe.open_phone_calls == 1


def test_persistence_open_saves_alias_routes_to_phone_saves() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_phone_persistence_actions(probe, "PERSISTENCE_OPEN_SAVES", None)

    assert handled is True
    assert probe.menu_handler.phone_saves_calls == 1


def test_needs_bathroom_alias_routes_to_gabinetto_use() -> None:
    probe = _NeedsProbe()

    handled = Game._resolve_hygiene_actions(probe, "NEEDS_BATHROOM", None)

    assert handled is True
    assert probe.dialogue.close_calls == 1
    assert probe.fede.needs.bathroom_today == 0.0
    assert probe.messages


def test_needs_sleep_alias_routes_to_sleep() -> None:
    probe = _SleepProbe()

    handled = Game._resolve_rest_and_sleep_actions(probe, "NEEDS_SLEEP", 1)

    assert handled is True
    assert probe.needs_system.update_calls == [30.0]
    assert probe.fede.sleep_calls == [1]
    assert probe.delivery_system.miss_calls == 1
    assert probe.dialogue.close_calls == 1
    assert probe.popups


def test_interaction_door_exit_alias_routes_to_exit_door_menu() -> None:
    probe = _OutdoorProbe()

    handled = Game._resolve_outdoor_misc_actions(probe, "INTERACTION_DOOR_EXIT", None)

    assert handled is True
    assert probe.say_calls


def test_house_clean_table_alias_routes_to_clean_table() -> None:
    probe = _HouseCleanProbe()

    handled = Game._resolve_hygiene_actions(probe, "HOUSE_CLEAN_TABLE", None)

    assert handled is True
    assert probe.house.clean_calls == 1
    assert probe.messages


def test_economy_check_balance_alias_routes_to_phone_bank() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_phone_and_lottery_actions(probe, "ECONOMY_CHECK_BALANCE", None)

    assert handled is True
    assert probe.menu_handler.phone_bank_calls == 1


def test_interaction_examine_delivery_alias_routes_to_view_pending() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_phone_and_lottery_actions(
        probe, "INTERACTION_EXAMINE_DELIVERY", "mario"
    )

    assert handled is True
    assert probe.pending_owners == ["mario"]


def test_tv_channel_with_invalid_payload_is_ignored_safely() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_media_actions(probe, "TV_CHANNEL", "not-a-number")

    assert handled is True


def test_needs_sleep_with_invalid_payload_is_ignored_safely() -> None:
    probe = _SleepProbe()

    handled = Game._resolve_rest_and_sleep_actions(probe, "NEEDS_SLEEP", "nan")

    assert handled is True
    assert probe.needs_system.update_calls == []
    assert probe.fede.sleep_calls == []


def test_persistence_save_slot_with_invalid_payload_is_ignored_safely() -> None:
    probe = _ActionAliasProbe()

    handled = Game._resolve_phone_persistence_actions(probe, "PERSISTENCE_SAVE_SLOT", "bad-slot")

    assert handled is True
