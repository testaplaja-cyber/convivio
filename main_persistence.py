"""
main_persistence.py
Helper functions for save/load operations extracted from `main.py`.
These functions operate on a `game` object (the Game instance) and
are intentionally conservative about types to make extraction safe.
"""

import logging
from typing import Any

from main_types import SavePayload

logger = logging.getLogger(__name__)


def build_save_payload(game: Any) -> SavePayload:
    """Build a save payload dict from `game` instance."""
    # conservative construction
    rare_flags: dict = {}
    if hasattr(game, "rare"):
        try:
            rare_flags = dict(getattr(game.rare, "flags", {}))
        except Exception:
            rare_flags = {}

    payload: dict = {
        "slot_info": f"{game.DAYS[game.time.day]} {game.fmt_time(game.time.minutes)}",
        "rare": rare_flags,
        "learned_recipes": list(getattr(game, "learned_recipes", set())),
        "tv_cooking_show_today_shown": bool(getattr(game, "tv_cooking_show_today_shown", False)),
        "window": {
            "dirt": float(getattr(game.window, "dirt", 0.0)),
            "last_clean_day": int(getattr(game.window, "last_clean_day", -1)),
            "wind_chain_active": bool(getattr(game.window, "wind_chain_active", False)),
            "wind_chain_step": int(getattr(game.window, "wind_chain_step", 0)),
            "wind_chain_start_game_min": float(
                getattr(game.window, "wind_chain_start_game_min", 0.0)
            ),
        },
        "weather": {
            "kind": str(getattr(game.weather, "kind", "Soleggiato")),
            "next_change_game_min": float(getattr(game.weather, "next_change_game_min", 360.0)),
        },
        "fridge": {
            "items": [
                {
                    "name": it.name,
                    "nutrition": getattr(it, "nutrition", 0.0),
                    "created_game_min": getattr(it, "created_game_min", 0),
                    "base_quality": getattr(it, "base_quality", 3),
                    "source": getattr(it, "source", ""),
                    "stored_in_fridge": getattr(it, "stored_in_fridge", False),
                    "correct_storage": getattr(it, "correct_storage", "fridge"),
                    "correct_ingredients": getattr(it, "correct_ingredients", False),
                }
                for it in getattr(game.fridge, "items", [])
            ]
        },
        "pantry": {
            "items": [
                {
                    "name": it.name,
                    "nutrition": getattr(it, "nutrition", 0.0),
                    "created_game_min": getattr(it, "created_game_min", 0),
                    "base_quality": getattr(it, "base_quality", 3),
                    "source": getattr(it, "source", ""),
                    "stored_in_fridge": getattr(it, "stored_in_fridge", False),
                    "correct_storage": getattr(it, "correct_storage", "pantry"),
                    "correct_ingredients": getattr(it, "correct_ingredients", False),
                }
                for it in getattr(game.pantry, "items", [])
            ]
        },
        "lottery": {},
        "bank": {},
        "news": {},
    }
    try:
        # lottery/bank/news are complex; copy minimal safe fields
        payload["lottery"] = {
            "total_spent": getattr(game.lottery, "total_spent", 0.0),
            "total_won": getattr(game.lottery, "total_won", 0.0),
            "last_draw_day": getattr(game.lottery, "last_draw_day", -1),
            "last_draw_game_minutes": getattr(game.lottery, "last_draw_game_minutes", -1440.0),
            "winning_history": list(getattr(game.lottery, "winning_history", [])),
            "number_frequency": dict(getattr(game.lottery, "number_frequency", {})),
        }
        payload["bank"] = {
            "saldo": float(getattr(game.bank, "saldo", 0.0)),
            "ultimo_movimento": getattr(game.bank, "ultimo_movimento", ""),
            "history": list(getattr(game.bank, "history", [])),
        }
        payload["news"] = {
            "last_sports_check_day": getattr(game.news, "last_sports_check_day", -1),
            "milan_last_result": getattr(game.news, "milan_last_result", "") or "",
            "articles": list(getattr(game.news, "articles", [])),
        }
    except Exception:
        logger.exception("Partial save payload build failed", exc_info=True)
    return payload  # type: ignore[return-value]


def load_from_slot_data(game: Any, saved: SavePayload) -> None:
    """Load minimal state from saved slot dict into `game` instance."""
    try:
        # rare
        r = saved.get("rare", {})
        if hasattr(game, "rare"):
            try:
                game.rare.flags = dict(r)
            except Exception:
                game.rare.flags = {}

        # learned recipes
        learned_list = saved.get("learned_recipes", [])
        game.learned_recipes = set(learned_list) if isinstance(learned_list, list) else set()

        # tv flag
        game.tv_cooking_show_today_shown = bool(saved.get("tv_cooking_show_today_shown", False))

        # window
        w = saved.get("window", {})
        if hasattr(game, "window"):
            game.window.dirt = float(w.get("dirt", 0.0))
            game.window.last_clean_day = int(w.get("last_clean_day", -1))
            game.window.wind_chain_active = bool(w.get("wind_chain_active", False))
            game.window.wind_chain_step = int(w.get("wind_chain_step", 0))
            game.window.wind_chain_start_game_min = float(w.get("wind_chain_start_game_min", 0.0))

        # weather
        wea = saved.get("weather", {})
        if hasattr(game, "weather"):
            game.weather.kind = str(wea.get("kind", "Soleggiato"))
            game.weather.next_change_game_min = float(wea.get("next_change_game_min", 360.0))

        # fridge and pantry reconstruction left to game logic if needed
    except Exception:
        logger.exception("Failed to load from slot data", exc_info=True)
