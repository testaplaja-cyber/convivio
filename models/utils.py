"""Game utility functions: helpers, file operations, constants."""

import json
import logging
import os
import random
from typing import Any, cast

logger = logging.getLogger(__name__)

# Constants from main.py
SAVES_DIR = "saves"
SAVE_SLOTS = 10
SAVE_PATH = "save_state.json"

# Import from data_food
from data_food import INGREDIENT_NUTRITION, RECIPES

# Import delivery constants from config
try:
    from config import (
        DELIVERY_MAX_REAL_SECONDS,
        DELIVERY_MEAN_REAL_SECONDS,
        DELIVERY_MIN_REAL_SECONDS,
    )
except ImportError:
    # Fallback constants
    DELIVERY_MEAN_REAL_SECONDS = 4.0
    DELIVERY_MIN_REAL_SECONDS = 2.0
    DELIVERY_MAX_REAL_SECONDS = 12.0

# Import utilities from main utils module
try:
    from utils import is_night, weighted_choice
except ImportError:
    # Fallback: provide stub functions
    def is_night(minutes: float) -> bool:
        """Check if it's night (19:00-06:00)."""
        h = int(minutes // 60) % 24
        return h >= 19 or h < 6

    def weighted_choice(items: list[tuple[float, Any]]) -> Any:
        """Random choice with weights: [(weight, item), ...]."""
        return random.choices([x[1] for x in items], weights=[x[0] for x in items], k=1)[0]


def clamp(v: float, lo: float, hi: float) -> float:
    """Clamp value between lo and hi."""
    return max(lo, min(hi, v))


def fmt_time(game_minutes: float) -> str:
    """Format game minutes as HH:MM string."""
    h = int(game_minutes // 60) % 24
    m = int(game_minutes % 60)
    return f"{h:02d}:{m:02d}"


def exp_sample(mean: float) -> float:
    """Sample from exponential distribution."""
    return random.expovariate(1.0 / mean)


def sample_delivery_eta() -> float:
    """Sample delivery ETA from exponential distribution."""
    eta = exp_sample(DELIVERY_MEAN_REAL_SECONDS)
    return clamp(eta, DELIVERY_MIN_REAL_SECONDS, DELIVERY_MAX_REAL_SECONDS)


def pick_offerta_del_giorno() -> tuple[str, float, bool]:
    """Pick a random daily offer."""
    if random.random() < 0.5:
        return random.choice([("Pizza", 1.00, True), ("Kebab", 1.00, True)])
    return random.choice([("Poke", 0.85, False), ("Sushi", 0.80, False)])


def calculate_recipe_nutrition(recipe_name: str) -> float:
    """Calculate nutrition of a recipe: sum of ingredients / 1.45."""
    if recipe_name not in RECIPES:
        return 0.5

    ingredients, _, _ = RECIPES[recipe_name]
    total_nutrition = 0.0

    for ing_name, qty in ingredients:
        if ing_name in INGREDIENT_NUTRITION:
            total_nutrition += INGREDIENT_NUTRITION[ing_name] * qty

    return max(0.1, min(1.0, total_nutrition / 1.45))


def load_save() -> dict[str, Any]:
    """Load persistent game state."""
    if not os.path.exists(SAVE_PATH):
        return {"rare": {}, "window": {}, "weather": {}, "fridge": {}, "pantry": {}}
    try:
        with open(SAVE_PATH, encoding="utf-8") as f:
            return cast(dict[str, Any], json.load(f))
    except Exception as e:
        logger.debug("load_save failed: %s", e, exc_info=True)
        return {"rare": {}, "window": {}, "weather": {}, "fridge": {}, "pantry": {}}


def save_state(payload: dict[str, Any]) -> None:
    """Save persistent game state."""
    try:
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.exception("save_state failed: %s", e, exc_info=True)


def get_save_slot_path(slot: int) -> str:
    """Get path for a specific save slot (0-9)."""
    if not os.path.exists(SAVES_DIR):
        os.makedirs(SAVES_DIR)
    return os.path.join(SAVES_DIR, f"save_slot_{slot}.json")


def save_to_slot(payload: dict[str, Any], slot: int) -> bool:
    """Save game state to a specific slot (0-9)."""
    if slot < 0 or slot >= SAVE_SLOTS:
        return False
    try:
        path = get_save_slot_path(slot)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logger.exception("save_to_slot failed: %s", e, exc_info=True)
        return False


def load_from_slot(slot: int) -> dict[str, Any] | None:
    """Load game state from a specific slot (0-9)."""
    if slot < 0 or slot >= SAVE_SLOTS:
        return None
    try:
        path = get_save_slot_path(slot)
        if not os.path.exists(path):
            return None
        with open(path, encoding="utf-8") as f:
            return cast(dict[str, Any], json.load(f))
    except Exception as e:
        logger.debug("load_from_slot failed for slot %s: %s", slot, e, exc_info=True)
        return None


def get_save_slot_info(slot: int) -> str | None:
    """Get human-readable info about a save slot (day/time or 'Vuoto')."""
    data = load_from_slot(slot)
    if not data:
        return None
    return cast(str | None, data.get("slot_info", "Salvato"))
