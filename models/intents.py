"""Intent pattern: Actions emitted by UI and systems."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class IntentType(Enum):
    """Enumeration of all possible game intents/actions."""

    # ================== PHONE MENU ==================
    PHONE_OPEN = "phone_open"
    PHONE_CLOSE = "phone_close"
    PHONE_NAVIGATE_UP = "phone_navigate_up"
    PHONE_NAVIGATE_DOWN = "phone_navigate_down"
    PHONE_SELECT_ITEM = "phone_select_item"
    PHONE_BACK = "phone_back"

    # ================== DELIVERY ==================
    DELIVERY_ORDER = "delivery_order"  # payload: selection (str or tuple)
    DELIVERY_SPESA_START = "delivery_spesa_start"
    DELIVERY_PICKUP = "delivery_pickup"
    DELIVERY_ORGANIZE_MINIGAME = "delivery_organize_minigame"
    DELIVERY_PLACE_INGREDIENT = "delivery_place_ingredient"  # payload: item_name, location

    # ================== COOKING ==================
    COOKING_VIEW_RECIPES = "cooking_view_recipes"
    COOKING_COOK_RECIPE = "cooking_cook_recipe"  # payload: recipe_name
    COOKING_SELECT_INGREDIENT = "cooking_select_ingredient"  # payload: ingredient, qty
    COOKING_COOK_FROM_INVENTORY = "cooking_cook_from_inventory"
    COOKING_COOK_PAN_ITEM = "cooking_cook_pan_item"  # payload: ingredient
    COOKING_EAT_FOOD = "cooking_eat_food"  # payload: item_idx
    COOKING_PROGRESS = "cooking_progress"  # payload: dirt_delta, elapsed_min
    COOKING_READY = "cooking_ready"  # payload: popup_msg
    COOKING_BURNED = "cooking_burned"  # payload: popup_msg

    # ================== CHARACTER NEEDS ==================
    NEEDS_SLEEP = "needs_sleep"  # payload: duration_hours
    NEEDS_HYGIENE = "needs_hygiene"  # payload: type (shower/wash)
    NEEDS_EAT = "needs_eat"  # payload: food_item_idx
    NEEDS_BATHROOM = "needs_bathroom"
    NEEDS_UPDATE_PASSIVE = (
        "needs_update_passive"  # payload: hygiene_delta, bathroom_delta, frustrazione_delta
    )
    NEEDS_CRITICAL_SPIKE = (
        "needs_critical_spike"  # payload: need_type, frustrazione, popup_msg, rare_flag
    )

    # ================== INTERACTION ==================
    INTERACTION_EXAMINE = "interaction_examine"  # payload: obj_id
    INTERACTION_USE = "interaction_use"  # payload: obj_id
    INTERACTION_EXAMINE_DELIVERY = "interaction_examine_delivery"
    INTERACTION_DOOR_EXIT = "interaction_door_exit"

    # ================== ECONOMY ==================
    ECONOMY_SPEND = "economy_spend"  # payload: amount, reason
    ECONOMY_EARN = "economy_earn"  # payload: amount, reason
    ECONOMY_CHECK_BALANCE = "economy_check_balance"

    # ================== LOTTERY ==================
    LOTTERY_VIEW_STATS = "lottery_view_stats"
    LOTTERY_START_SELECTION = "lottery_start_selection"
    LOTTERY_SELECT_NUMBER = "lottery_select_number"  # payload: number
    LOTTERY_BUY_TICKET = "lottery_buy_ticket"  # payload: numbers, cost

    # ================== TV ==================
    TV_WATCH_LOTTO = "tv_watch_lotto"
    TV_WATCH_AFFARI_TUOI = "tv_watch_affari_tuoi"
    TV_WATCH_NEWS = "tv_watch_news"

    # ================== HOUSE ==================
    HOUSE_CLEAN_TABLE = "house_clean_table"
    HOUSE_CLEAN_WINDOW = "house_clean_window"
    HOUSE_UPDATE_TABLE_DIRT = "house_update_table_dirt"  # payload: frustrazione_delta, popup_msg
    HOUSE_UPDATE_WINDOW_DIRT = "house_update_window_dirt"  # payload: dirt_delta

    # ================== WEATHER ==================
    WEATHER_CHANGE = "weather_change"  # payload: new_weather, next_change_min

    # ================== HEALTH ==================
    DISEASE_UPDATE = "disease_update"  # payload: person_id, disease_name, insoddisfazione_delta
    DISEASE_CONTRACTED = "disease_contracted"  # payload: person_id, disease_name, popup_msg
    CONTAGION_OCCURRED = "contagion_occurred"  # payload: infector_id, exposed_id, disease_name

    # ================== NPC ==================
    NPC_MOVE = "npc_move"  # payload: npc_id, target_x, target_y, facing

    # ================== DELIVERY ==================
    DELIVERY_ARRIVED = "delivery_arrived"  # payload: food_name, hot
    DELIVERY_LOST = "delivery_lost"  # payload: food_name, frustrazione
    DELIVERY_TIMEOUT_FRUSTRATION = "delivery_timeout_frustration"  # payload: frustrazione_delta

    # ================== LOTTERY ==================
    LOTTERY_DRAW = "lottery_draw"  # payload: matches, winnings, numbers
    LOTTERY_WINNINGS = "lottery_winnings"  # payload: amount, matches

    # ================== NEWS ==================
    NEWS_ARTICLE_GENERATED = "news_article_generated"  # payload: article_text

    # ================== AFFARI TUOI ==================
    AFFARI_TUOI_OFFER = "affari_tuoi_offer"  # payload: offer_amount, current_value

    # ================== EVENTS ==================
    EVENT_FORCED_EVENT = "event_forced_event"  # payload: event_id, variant
    EVENT_STORY_PROGRESSION = "event_story_progression"

    # ================== TIME ==================
    TIME_ADVANCE = "time_advance"  # payload: game_minutes


@dataclass
class Intent:
    """Represents a single game action/intent.

    Attributes:
        intent_type: Type of action (IntentType enum).
        payload: Dictionary of parameters for the action.
        source: Where this intent came from ("ui", "interaction", "system", "auto", "event").
        timestamp_game_min: Game time when intent was generated.
    """

    intent_type: IntentType
    payload: dict[str, Any] = field(default_factory=dict)
    source: str = "unknown"
    timestamp_game_min: float = 0.0

    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"Intent({self.intent_type.value}, source={self.source})"
