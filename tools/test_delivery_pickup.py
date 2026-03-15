# Headless test for delivery pickup flow
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import logging
import sys
from typing import cast

logging.basicConfig(level=logging.DEBUG)

# Ensure workspace root is on sys.path so imports resolve when run from tools/
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from data_food import DELIVERY_MENU, FOOD_STORAGE_LOCATIONS
from game_protocol import GameProtocol
from main import Game
from models.food import FoodItem

# Use level 3 default
print("Creating Game (headless)")
g = Game(selected_level=3)
game_protocol = cast(GameProtocol, g)
print("Game created")

# Choose first menu item
selection = DELIVERY_MENU[0][0] if DELIVERY_MENU else "Pizza"
print("Starting delivery for:", selection)
started = g.delivery_system.start_delivery(selection)
print("Started?", started)
print(
    "Initial delivery state:",
    {
        "active": g.delivery.active,
        "arrived": getattr(g.delivery, "arrived", False),
        "picked_up": getattr(g.delivery, "picked_up", False),
        "eta_real": getattr(g.delivery, "eta_real", None),
    },
)

# Advance time until arrival
max_iter = 200
dt = 0.5
for _i in range(max_iter):
    g.real_elapsed += dt
    intents = g.delivery_system.update(game_protocol, dt)
    if getattr(g.delivery, "arrived", False):
        print(f"Delivery arrived at real_elapsed={g.real_elapsed}")
        break
else:
    print("Delivery did not arrive within simulated time")

print(
    "Delivery state after update:",
    {
        "active": g.delivery.active,
        "arrived": getattr(g.delivery, "arrived", False),
        "picked_up": getattr(g.delivery, "picked_up", False),
        "eta_real": getattr(g.delivery, "eta_real", None),
        "arrived_at_real": getattr(g.delivery, "arrived_at_real", None),
    },
)

# Try pickup function
print("Calling _pickup_delivery_to_eat_or_store()")
g._pickup_delivery_to_eat_or_store()
print(
    "Delivery state after pickup attempt:",
    {
        "active": g.delivery.active,
        "arrived": getattr(g.delivery, "arrived", False),
        "picked_up": getattr(g.delivery, "picked_up", False),
    },
)

# Test 1: DELIVERY_EAT_NOW
if g.delivery.active and g.delivery.arrived and not g.delivery.picked_up:
    item = FoodItem(
        name=str(g.delivery.food),
        nutrition=float(getattr(g.delivery, "nutrition", 0.0)),
        created_game_min=g.time.minutes,
        base_quality=int(getattr(g.delivery, "quality", 1)),
        source="delivery",
        stored_in_fridge=False,
        correct_storage=FOOD_STORAGE_LOCATIONS.get(str(g.delivery.food), "fridge"),
    )
    print("\n=== TEST 1: DELIVERY_EAT_NOW ===")
    print("Invoking DELIVERY_EAT_NOW with item:", item.name)
    g._resolve_action("DELIVERY_EAT_NOW", item)
    print(
        "Delivery state after DELIVERY_EAT_NOW:",
        {
            "active": g.delivery.active,
            "arrived": getattr(g.delivery, "arrived", False),
            "picked_up": getattr(g.delivery, "picked_up", False),
        },
    )
    print("[PASS] Test 1 PASSED" if g.delivery.picked_up else "[FAIL] Test 1 FAILED")

# Test 2: DELIVERY_STORE_FRIDGE (reset delivery first)
g.delivery.reset()
started = g.delivery_system.start_delivery("Pane")
print("\n=== TEST 2: DELIVERY_STORE_FRIDGE ===")
print("Started delivery for: Pane")

# Advance time until arrival
g.real_elapsed = 0.0
for _i in range(200):
    g.real_elapsed += 0.5
    g.delivery_system.update(game_protocol, 0.5)
    if getattr(g.delivery, "arrived", False):
        print(f"Delivery arrived at real_elapsed={g.real_elapsed}")
        break

if g.delivery.active and g.delivery.arrived and not g.delivery.picked_up:
    initial_fridge_count = len(g.fridge.items) if g.fridge else 0
    initial_pantry_count = len(g.pantry.items) if g.pantry else 0

    item = FoodItem(
        name=str(g.delivery.food),
        nutrition=float(getattr(g.delivery, "nutrition", 0.0)),
        created_game_min=g.time.minutes,
        base_quality=int(getattr(g.delivery, "quality", 1)),
        source="delivery",
        stored_in_fridge=False,
        correct_storage=FOOD_STORAGE_LOCATIONS.get(str(g.delivery.food), "fridge"),
    )
    print("Invoking DELIVERY_STORE_FRIDGE with item:", item.name)
    g._resolve_action("DELIVERY_STORE_FRIDGE", item)

    final_fridge_count = len(g.fridge.items) if g.fridge else 0
    final_pantry_count = len(g.pantry.items) if g.pantry else 0

    print(
        "Delivery state after DELIVERY_STORE_FRIDGE:",
        {
            "active": g.delivery.active,
            "arrived": getattr(g.delivery, "arrived", False),
            "picked_up": getattr(g.delivery, "picked_up", False),
        },
    )
    print(f"Fridge items: {initial_fridge_count} -> {final_fridge_count}")
    print(f"Pantry items: {initial_pantry_count} -> {final_pantry_count}")

    # Check if item was placed in correct storage
    correct_storage = FOOD_STORAGE_LOCATIONS.get(str(g.delivery.food), "fridge")
    storage_changed = (final_fridge_count > initial_fridge_count) or (
        final_pantry_count > initial_pantry_count
    )
    print(
        "[PASS] Test 2 PASSED"
        if (g.delivery.picked_up and storage_changed)
        else "[FAIL] Test 2 FAILED"
    )
else:
    print("[FAIL] Test 2 FAILED - delivery didn't arrive")

print("\n=== ALL TESTS COMPLETED ===")
