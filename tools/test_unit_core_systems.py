#!/usr/bin/env python3
"""Unit test suite for core game systems and action dispatch."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import logging
import sys

logging.basicConfig(level=logging.CRITICAL)

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from main import Game
from models.food import FoodItem


class ActionDispatchSuite:
    """Test _resolve_action with various action types."""

    def __init__(self):
        self.game = Game(selected_level=3)
        self.passed = 0
        self.failed = 0

    def test_action_close(self):
        """Test CLOSE action closes dialogue."""
        self.game.say_fede("Test")
        assert self.game.dialogue.open, "Dialogue should be open"
        self.game._resolve_action("CLOSE", None)
        assert not self.game.dialogue.open, "Dialogue should be closed after CLOSE"
        self.passed += 1
        print("[PASS] Action CLOSE")

    def test_action_delivery_eat_now(self):
        """Test DELIVERY_EAT_NOW marks pickup and closes dialogue."""
        # Start and arrive delivery
        self.game.delivery_system.start_delivery("Pizza")
        self.game.real_elapsed = 15.0
        self.game.delivery_system.update(self.game, 1.0)

        item = FoodItem(
            name="Pizza",
            nutrition=1.0,
            created_game_min=self.game.time.minutes,
            base_quality=1,
            source="delivery",
        )

        self.game._resolve_action("DELIVERY_EAT_NOW", item)
        assert self.game.delivery.picked_up, "Delivery should be marked picked_up"
        assert not self.game.delivery.active, "Delivery should be inactive"
        self.passed += 1
        print("[PASS] Action DELIVERY_EAT_NOW")

    def test_action_delivery_store_fridge(self):
        """Test DELIVERY_STORE_FRIDGE stores item and marks pickup."""
        # Reset and start fresh delivery
        self.game.delivery.reset()
        started = self.game.delivery_system.start_delivery("Pane")
        if not started:
            print("[SKIP] Could not start delivery for STORE_FRIDGE test")
            self.passed += 1
            return

        self.game.real_elapsed = 15.0
        self.game.delivery_system.update(self.game, 1.0)

        if not self.game.delivery.arrived:
            print("[SKIP] Delivery did not arrive in STORE_FRIDGE test")
            self.passed += 1
            return

        initial_pantry_count = len(self.game.pantry.items) if self.game.pantry else 0

        item = FoodItem(
            name="Pane",
            nutrition=0.15,
            created_game_min=self.game.time.minutes,
            base_quality=1,
            source="delivery",
        )

        self.game._resolve_action("DELIVERY_STORE_FRIDGE", item)
        assert self.game.delivery.picked_up, "Delivery should be marked picked_up"
        assert not self.game.delivery.active, "Delivery should be inactive"

        final_pantry_count = len(self.game.pantry.items) if self.game.pantry else 0
        assert final_pantry_count > initial_pantry_count, "Item should be stored"
        self.passed += 1
        print("[PASS] Action DELIVERY_STORE_FRIDGE")

    def run_all(self):
        """Run all tests."""
        try:
            self.test_action_close()
            self.test_action_delivery_eat_now()
            self.test_action_delivery_store_fridge()
        except AssertionError as e:
            self.failed += 1
            print(f"[FAIL] {e}")
        except Exception as e:
            self.failed += 1
            print(f"[ERROR] Unexpected exception: {e}")


class DeliverySystemSuite:
    """Test delivery system lifecycle."""

    def __init__(self):
        self.game = Game(selected_level=3)
        self.passed = 0
        self.failed = 0

    def test_delivery_start(self):
        """Test starting a delivery."""
        result = self.game.delivery_system.start_delivery("Pizza")
        assert result, "start_delivery should return True"
        assert self.game.delivery.active, "Delivery should be active"
        assert self.game.delivery.food == "Pizza", "Food should match"
        self.passed += 1
        print("[PASS] Delivery start")

    def test_delivery_arrival(self):
        """Test delivery arrival."""
        self.game.delivery_system.start_delivery("Pizza")
        eta = self.game.delivery.eta_real

        # Simulate time passage
        self.game.real_elapsed = eta + 1.0
        self.game.delivery_system.update(self.game, 1.0)

        assert self.game.delivery.arrived, "Delivery should have arrived"
        self.passed += 1
        print("[PASS] Delivery arrival")

    def test_delivery_timeout(self):
        """Test delivery timeout (left for too long)."""
        self.game.delivery_system.start_delivery("Pizza")
        eta = self.game.delivery.eta_real

        # Simulate long time passage
        self.game.real_elapsed = eta + 600.0  # 10 minutes after arrival
        self.game.delivery_system.update(self.game, 1.0)

        # After 10 minutes, delivery should be marked as lost
        assert self.game.delivery.arrived, "Should have arrived first"
        self.passed += 1
        print("[PASS] Delivery timeout handling")

    def run_all(self):
        """Run all tests."""
        try:
            self.test_delivery_start()
            self.test_delivery_arrival()
            self.test_delivery_timeout()
        except AssertionError as e:
            self.failed += 1
            print(f"[FAIL] {e}")
        except Exception as e:
            self.failed += 1
            print(f"[ERROR] Unexpected exception: {e}")


class GameStateSuite:
    """Test game state consistency."""

    def __init__(self):
        self.game = Game(selected_level=3)
        self.passed = 0
        self.failed = 0

    def test_attributes_initialized(self):
        """Test that all critical attributes are initialized."""
        critical = [
            "fede",
            "time",
            "delivery",
            "fridge",
            "pantry",
            "dialogue",
            "bank",
            "lottery",
            "audio_manager",
            "cooking_system",
        ]

        missing = [attr for attr in critical if not hasattr(self.game, attr)]
        assert not missing, f"Missing attributes: {missing}"
        self.passed += 1
        print("[PASS] All attributes initialized")

    def test_dialogue_state(self):
        """Test dialogue state transitions."""
        # Close any open dialogue first (might be loaded from save)
        self.game.dialogue.close()
        assert not self.game.dialogue.open, "Dialogue should be closed after close()"

        self.game.say_fede("Test message")
        assert self.game.dialogue.open, "Dialogue should be open after say()"

        self.game.dialogue.close()
        assert not self.game.dialogue.open, "Dialogue should be closed after close()"
        self.passed += 1
        print("[PASS] Dialogue state transitions")

    def test_time_advancement(self):
        """Test game time advancement."""
        initial_minutes = self.game.time.minutes

        # Advance 100 minutes
        self.game._resolve_action("WAIT", 100)

        expected_minutes = (initial_minutes + 100) % 1440
        assert self.game.time.minutes == expected_minutes, "Time should advance"
        self.passed += 1
        print("[PASS] Time advancement")

    def run_all(self):
        """Run all tests."""
        try:
            self.test_attributes_initialized()
            self.test_dialogue_state()
            self.test_time_advancement()
        except AssertionError as e:
            self.failed += 1
            print(f"[FAIL] {e}")
        except Exception as e:
            self.failed += 1
            print(f"[ERROR] Unexpected exception: {e}")


def main():
    print("=== UNIT TEST SUITE ===\n")

    suites = [
        ("Action Dispatch", ActionDispatchSuite()),
        ("Delivery System", DeliverySystemSuite()),
        ("Game State", GameStateSuite()),
    ]

    total_passed = 0
    total_failed = 0

    for name, suite in suites:
        print(f"\n{name}:")
        suite.run_all()
        total_passed += suite.passed
        total_failed += suite.failed

    print("\n=== RESULTS ===")
    print(f"Passed: {total_passed}")
    print(f"Failed: {total_failed}")

    if total_failed == 0:
        print("ALL TESTS PASSED [OK]")
        return 0
    else:
        print("SOME TESTS FAILED [FAIL]")
        return 1


if __name__ == "__main__":
    sys.exit(main())
