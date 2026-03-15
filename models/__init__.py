"""Models package: character, game state, game events, meta (levels), intents, and utils."""

# Intent pattern
# Character models
from models.character import MILANO, Archetypes, Federica, Item, Needs, Spirit

# Food system and environment models
from models.food import (
    CookingState,
    FoodItem,
    FridgeState,
    PantryState,
    RareState,
    WeatherState,
    WindowState,
)

# Game events models
from models.game_events import Choice, DeliveryState, Dialogue, EventContext, GameEvent

# Game state models
from models.game_state import (
    BankState,
    BunduState,
    HouseState,
    LotteryState,
    NewsState,
    Progression,
    RentState,
    TimedEffect,
    TimeState,
)
from models.intents import Intent, IntentType, action_aliases, intent_aliases

# Meta (level/character progression) models
from models.meta import LEVELS, Character, Level

# Utility functions
from models.utils import (
    calculate_recipe_nutrition,
    clamp,
    exp_sample,
    fmt_time,
    get_save_slot_info,
    get_save_slot_path,
    load_from_slot,
    load_save,
    pick_offerta_del_giorno,
    sample_delivery_eta,
    save_state,
    save_to_slot,
)

__all__ = [
    # Intent pattern
    "Intent",
    "IntentType",
    "action_aliases",
    "intent_aliases",
    # Character
    "MILANO",
    "Spirit",
    "Archetypes",
    "Needs",
    "Item",
    "Federica",
    # Game state
    "TimeState",
    "TimedEffect",
    "Progression",
    "HouseState",
    "BankState",
    "RentState",
    "BunduState",
    "LotteryState",
    "NewsState",
    # Game events
    "Choice",
    "Dialogue",
    "DeliveryState",
    "EventContext",
    "GameEvent",
    # Food system and environment
    "FoodItem",
    "FridgeState",
    "PantryState",
    "WindowState",
    "WeatherState",
    "RareState",
    "CookingState",
    # Meta
    "Character",
    "Level",
    "LEVELS",
    # Utils
    "clamp",
    "fmt_time",
    "exp_sample",
    "sample_delivery_eta",
    "pick_offerta_del_giorno",
    "calculate_recipe_nutrition",
    "load_save",
    "save_state",
    "get_save_slot_path",
    "save_to_slot",
    "load_from_slot",
    "get_save_slot_info",
]
