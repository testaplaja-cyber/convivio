from __future__ import annotations

from models.intents import action_aliases


def test_action_aliases_returns_group_for_lottery_buy_ticket() -> None:
    aliases = action_aliases("LOTTERY_BUY_TICKET")
    assert aliases == {"LOTTERY_BUY", "LOTTERY_BUY_TICKET"}


def test_action_aliases_returns_group_for_delivery_order() -> None:
    aliases = action_aliases("DELIVERY_ORDER")
    assert aliases == {"PHONE_ORDER", "DELIVERY_ORDER"}


def test_action_aliases_returns_group_for_phone_open() -> None:
    aliases = action_aliases("PHONE_OPEN")
    assert aliases == {"PHONE_BACK", "PHONE_OPEN"}


def test_action_aliases_returns_group_for_phone_close() -> None:
    aliases = action_aliases("PHONE_CLOSE")
    assert aliases == {"CLOSE", "PHONE_CLOSE"}


def test_action_aliases_returns_group_for_persistence_open_saves() -> None:
    aliases = action_aliases("PERSISTENCE_OPEN_SAVES")
    assert aliases == {"PHONE_SAVES", "PERSISTENCE_OPEN_SAVES"}


def test_action_aliases_returns_group_for_persistence_scroll() -> None:
    aliases = action_aliases("PERSISTENCE_SCROLL")
    assert aliases == {"PHONE_SCROLL", "PERSISTENCE_SCROLL"}


def test_action_aliases_returns_group_for_delivery_spesa_start() -> None:
    aliases = action_aliases("DELIVERY_SPESA_START")
    assert aliases == {"SPESA_CHECKOUT", "DELIVERY_SPESA_START"}


def test_action_aliases_returns_group_for_cooking_view_recipes() -> None:
    aliases = action_aliases("COOKING_VIEW_RECIPES")
    assert aliases == {"SHOW_RECIPES", "COOKING_VIEW_RECIPES"}


def test_action_aliases_returns_group_for_cooking_cook_recipe() -> None:
    aliases = action_aliases("COOKING_COOK_RECIPE")
    assert aliases == {"COOK_RECIPE", "COOKING_COOK_RECIPE"}


def test_action_aliases_returns_group_for_cooking_cook_pan_item() -> None:
    aliases = action_aliases("COOKING_COOK_PAN_ITEM")
    assert aliases == {"FRIDGE_COOK_PAN_START", "COOKING_COOK_PAN_ITEM"}


def test_action_aliases_returns_group_for_news_show_general() -> None:
    aliases = action_aliases("NEWS_SHOW_GENERAL")
    assert aliases == {"NEWS_GENERAL", "NEWS_SHOW_GENERAL"}


def test_action_aliases_returns_group_for_tv_watch_lotto() -> None:
    aliases = action_aliases("TV_WATCH_LOTTO")
    assert aliases == {"TV_LOTTO", "TV_WATCH_LOTTO"}


def test_action_aliases_returns_group_for_needs_bathroom() -> None:
    aliases = action_aliases("NEEDS_BATHROOM")
    assert aliases == {"GABINETTO_USE", "NEEDS_BATHROOM"}


def test_action_aliases_returns_group_for_needs_sleep() -> None:
    aliases = action_aliases("NEEDS_SLEEP")
    assert aliases == {"SLEEP", "NEEDS_SLEEP"}


def test_action_aliases_returns_group_for_interaction_door_exit() -> None:
    aliases = action_aliases("INTERACTION_DOOR_EXIT")
    assert aliases == {"EXIT_DOOR", "INTERACTION_DOOR_EXIT"}


def test_action_aliases_returns_group_for_house_clean_table() -> None:
    aliases = action_aliases("HOUSE_CLEAN_TABLE")
    assert aliases == {"CLEAN_TABLE", "HOUSE_CLEAN_TABLE"}


def test_action_aliases_returns_group_for_house_clean_window() -> None:
    aliases = action_aliases("HOUSE_CLEAN_WINDOW")
    assert aliases == {"WINDOW_CLEAN", "HOUSE_CLEAN_WINDOW"}


def test_action_aliases_returns_group_for_economy_check_balance() -> None:
    aliases = action_aliases("ECONOMY_CHECK_BALANCE")
    assert aliases == {"PHONE_BANK", "ECONOMY_CHECK_BALANCE"}


def test_action_aliases_returns_group_for_interaction_examine_delivery() -> None:
    aliases = action_aliases("INTERACTION_EXAMINE_DELIVERY")
    assert aliases == {"VIEW_PENDING", "INTERACTION_EXAMINE_DELIVERY"}


def test_action_aliases_returns_self_for_unknown_action() -> None:
    aliases = action_aliases("SOME_UNKNOWN_ACTION")
    assert aliases == {"SOME_UNKNOWN_ACTION"}
