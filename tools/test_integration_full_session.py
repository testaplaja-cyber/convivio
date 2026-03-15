#!/usr/bin/env python3
"""Full integration test: simulate a complete game session."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import logging
import sys
from typing import Any, cast

import pytest

logging.basicConfig(level=logging.CRITICAL)  # Suppress logs for clean output

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from data_food import DELIVERY_MENU, FOOD_STORAGE_LOCATIONS
from main import Game
from models.food import FoodItem


@pytest.fixture
def game() -> Game:
    """Provide an initialized game instance for pytest tests."""
    return Game(selected_level=3)


def test_game_initialization(game: Game):
    """Test that Game initializes without crashing."""
    assert game is not None


def test_game_attributes(game: Game):
    """Test that all critical attributes are initialized."""
    critical_attrs = [
        "audio_manager",
        "news_system",
        "social_system",
        "dialogue_system",
        "npc_system",
        "cooking_system",
        "active_npc_dialogue",
        "speed",
        "tooltip_alpha",
        "fede",
        "fridge",
        "pantry",
        "delivery",
        "time",
        "bank",
        "lottery",
        "dialogue",
        "room",
        "objects",
        "font",
        "clock",
        "screen",
    ]

    missing = []
    for attr in critical_attrs:
        if not hasattr(game, attr):
            missing.append(attr)

    assert not missing, f"Missing attributes: {missing}"


def test_delivery_lifecycle(game: Game):
    """Test complete delivery flow: order -> arrive -> pickup -> consume."""

    # Start delivery
    selection = DELIVERY_MENU[0][0] if DELIVERY_MENU else "Pizza"
    started = game.delivery_system.start_delivery(selection)
    assert started, "Could not start delivery"

    # Advance time to arrival
    max_iter = 200
    dt = 0.5
    arrived = False
    for _i in range(max_iter):
        game.real_elapsed += dt
        game.delivery_system.update(cast(Any, game), dt)
        if getattr(game.delivery, "arrived", False):
            arrived = True
            break

    assert arrived, "Delivery did not arrive"

    # Simulate user choice: DELIVERY_EAT_NOW
    if game.delivery.active and game.delivery.arrived and not game.delivery.picked_up:
        item = FoodItem(
            name=str(game.delivery.food),
            nutrition=float(getattr(game.delivery, "nutrition", 0.0)),
            created_game_min=game.time.minutes,
            base_quality=int(getattr(game.delivery, "quality", 1)),
            source="delivery",
            stored_in_fridge=False,
            correct_storage=FOOD_STORAGE_LOCATIONS.get(str(game.delivery.food), "fridge"),
        )
        game._resolve_action("DELIVERY_EAT_NOW", item)

    # Verify pickup was successful
    assert game.delivery.picked_up, "Delivery pickup not marked"
    assert not game.delivery.active, "Delivery still active after pickup"


def test_menu_navigation(game: Game):
    """Test that menu methods don't crash."""
    game.say_fede("Test message")
    game.dialogue.close()


def main():
    print("=== FULL INTEGRATION TEST ===\n")

    # Test 1: Init
    print("Test 1: Initialization")
    try:
        game = Game(selected_level=3)
    except Exception as e:
        print(f"[FAIL] Game initialization failed: {e}")
        return 1
    print()

    # Test 2: Attributes
    print("Test 2: Attributes")
    try:
        test_game_attributes(game)
        print("[PASS] All critical attributes exist")
    except AssertionError as e:
        print(f"[FAIL] {e}")
        return 1
    print()

    # Test 3: Delivery lifecycle
    print("Test 3: Delivery Lifecycle")
    try:
        test_delivery_lifecycle(game)
        print("[PASS] Delivery lifecycle complete")
    except AssertionError as e:
        print(f"[FAIL] {e}")
        return 1
    print()

    # Test 4: Menu navigation
    print("Test 4: Menu Navigation")
    try:
        test_menu_navigation(game)
        print("[PASS] Menu navigation OK")
    except Exception as e:
        print(f"[FAIL] Menu navigation failed: {e}")
        return 1
    print()

    print("=== ALL INTEGRATION TESTS PASSED ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
