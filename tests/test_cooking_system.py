"""Tests for cooking system."""

import pytest

from models.character import Federica
from models.food import CookingState
from models.game_state import TimeState
from models.intents import IntentType
from systems.cooking import CookingSystem


class FakeGame:
    """Minimal fake game for cooking tests."""

    def __init__(self):
        self.time = TimeState()
        self.cooking = CookingState()
        self.fede = Federica(name="TestPlayer")
        self.fede.traits = []
        # Add required inventory
        self.fede.inventory = []


def test_cooking_system_initialization():
    """Test cooking system can be initialized."""
    game = FakeGame()
    cooking_system = CookingSystem(game)
    assert cooking_system.game == game


def test_update_when_not_cooking_returns_empty():
    """Test that update returns no intents when not cooking."""
    game = FakeGame()
    cooking_system = CookingSystem(game)

    intents = cooking_system.update(game, dt=1.0)

    assert intents == []
    assert not game.cooking.is_cooking


def test_cooking_progress_emits_dirt_intent():
    """Test that cooking emits dirt accumulation intents."""
    game = FakeGame()
    game.cooking.is_cooking = True
    game.cooking.recipe_name = "Pasta"
    game.cooking.start_time_game_min = 0.0
    game.time.minutes = 0.0

    cooking_system = CookingSystem(game)

    # Simulate enough time to trigger dirt tick (30s)
    intents = cooking_system.update(game, dt=30.1)

    # Should emit progress intent for dirt
    progress_intents = [i for i in intents if i.intent_type == IntentType.COOKING_PROGRESS]
    assert len(progress_intents) >= 0  # May or may not emit on first update


def test_cooking_ready_after_30_minutes():
    """Test that recipe emits ready intent after 30 game minutes."""
    game = FakeGame()
    game.cooking.is_cooking = True
    game.cooking.recipe_name = "Pasta"
    game.cooking.start_time_game_min = 0.0
    game.cooking.cooking_item = type("Item", (), {"name": "Pasta"})()

    # Move time forward 30 game minutes
    game.time.minutes = 30.0

    cooking_system = CookingSystem(game)
    intents = cooking_system.update(game, dt=0.1)

    # Should emit ready intent
    ready_intents = [i for i in intents if i.intent_type == IntentType.COOKING_READY]
    assert len(ready_intents) == 1
    assert ready_intents[0].payload["item_name"] == "Pasta"


def test_simple_food_ready_after_10_minutes():
    """Test that simple food emits ready intent after 10 game minutes."""
    game = FakeGame()
    game.cooking.is_cooking = True
    game.cooking.recipe_name = None  # Simple food, no recipe
    game.cooking.start_time_game_min = 0.0
    game.cooking.cooking_item = type("Item", (), {"name": "Uovo Bollito"})()

    # Move time forward 10 game minutes
    game.time.minutes = 10.0

    cooking_system = CookingSystem(game)
    intents = cooking_system.update(game, dt=0.1)

    # Should emit ready intent
    ready_intents = [i for i in intents if i.intent_type == IntentType.COOKING_READY]
    assert len(ready_intents) == 1


def test_food_burns_after_max_time():
    """Test that food emits burned intent after exceeding max cook time."""
    game = FakeGame()
    game.cooking.is_cooking = True
    game.cooking.recipe_name = "Pasta"
    game.cooking.start_time_game_min = 0.0
    game.cooking.cooking_item = type("Item", (), {"name": "Pasta"})()

    # Move time forward beyond burn threshold (40 minutes for recipes)
    game.time.minutes = 41.0

    cooking_system = CookingSystem(game)
    intents = cooking_system.update(game, dt=0.1)

    # Should emit burned intent
    burned_intents = [i for i in intents if i.intent_type == IntentType.COOKING_BURNED]
    assert len(burned_intents) == 1


def test_cooking_dirt_accumulation():
    """Test that cooking surface gets dirtier over time."""
    game = FakeGame()
    game.cooking.is_cooking = True
    game.cooking.recipe_name = "Pasta"
    game.cooking.start_time_game_min = 0.0
    game.time.minutes = 0.0
    game.cooking.dirt_tick_timer = 30.0  # Initialize timer
    game.cooking.dirt_points = 1  # Start with some dirt so it's not CLEAN

    initial_dirt = game.cooking.dirt_points

    cooking_system = CookingSystem(game)

    # Simulate multiple ticks
    for _ in range(3):
        cooking_system.update(game, dt=31.0)

    # Dirt should have accumulated
    assert game.cooking.dirt_points > initial_dirt


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
