"""Protocol definition for Game class to resolve type checking with Mixins.

Questo file definisce un Protocol che specifica gli attributi che Game deve fornire.
Consente a mypy di validare le Mixin senza errori attr-defined.
"""

from typing import TYPE_CHECKING, Any, Protocol

"""Protocol definition for Game class to resolve type checking with Mixins.

Questo file definisce un Protocol che specifica gli attributi che Game deve fornire.
Consente a mypy di validare le Mixin senza errori attr-defined.
"""


if TYPE_CHECKING:
    import pygame

    from core.intent_router import IntentRouter
    from core.resource_manager import ResourceManager
    from core.systems_registry import SystemsRegistry
    from models.character import Federica
    from models.food import FridgeState, PantryState, RareState, WeatherState, WindowState
    from models.game_events import DeliveryState
    from models.game_state import (
        BankState,
        LotteryState,
        NewsState,
        Progression,
        RentState,
        TimeState,
    )
    from models.meta import Character
    from systems.npc import NPCSystem


class BankProtocol(Protocol):
    """Minimal bank API used by game logic."""

    def spend(self, amount: float, reason: str | None = None) -> bool: ...

    def withdraw(self, amount: float, reason: str | None = None) -> bool: ...
    def __getattr__(self, name: str) -> Any: ...


class LotteryProtocol(Protocol):
    """Minimal lottery API surface used by game logic."""

    def check_draw_time(self) -> bool: ...

    def buy_ticket(self, selection: Any) -> bool: ...
    def __getattr__(self, name: str) -> Any: ...


class NPCSystemProtocol(Protocol):
    """Minimal NPCSystem API expected by `Game` and systems."""

    def update(self, game: "GameProtocol", dt_game_minutes: int) -> list[Any]: ...
    def __getattr__(self, name: str) -> Any: ...


class GameProtocol(Protocol):
    """Protocol for Game class to enable type-safe Mixin composition.

    Definisce l'interfaccia minima che Game deve fornire ai Mixin.
    Usato per type checking (mypy) senza errori 'attr-defined'.
    """

    # ==================
    # Core attributes
    # ==================
    running: bool
    paused: bool
    selected_level: int
    current_level: Any
    speed: int
    real_elapsed: float
    clock: "pygame.time.Clock"
    screen: "pygame.Surface"
    window: "WindowState"

    # Display/UI sizes
    W: int
    H: int
    font: "pygame.font.Font"
    big: "pygame.font.Font"
    room: "pygame.Rect"

    # Character & state
    fede: "Federica"
    time: "TimeState"
    event_cooldown: float
    blackout_timer: float
    next_event_check: float
    extended_event_timer: float
    next_extended_event_check: float
    # Audio & managers
    audio_manager: Any

    # Economy & wallets
    person_wallets: dict[str, float]

    # UI & Dialogue
    dialogue: Any
    social_menu: Any
    popup_queue: list[tuple[str, list[str], list[Any]]]

    # Systems (all major systems)
    npc_system: "NPCSystem"
    social_system: Any
    dialogue_system: Any
    news_system: Any
    weather_system: Any
    house_system: Any
    health_system: Any
    delivery_system: Any
    delivery_handler: Any
    events_system: Any
    cooking_system: Any
    gym_system: Any
    hospital_system: Any
    menu_handler: Any
    news_handler: Any
    lottery_handler: Any
    affari_tuoi_system: Any

    # Core infrastructure
    systems_registry: "SystemsRegistry"
    intent_router: "IntentRouter"
    rm: "ResourceManager"
    extended_events: Any

    # Collections
    roommates: list["Character"]
    nearby_npc: str | None
    objects: list[dict[str, Any]]
    world_items: list[Any]
    assets: dict[str, "pygame.Surface | None"]
    # UI helper positions
    topleft: tuple[int, int]
    center: tuple[int, int]
    centerx: int
    centery: int

    # State containers
    rare: "RareState"
    weather: "WeatherState"
    fridge: "FridgeState"
    pantry: "PantryState"
    lottery: "LotteryState"
    bank: "BankState"
    news: "NewsState"
    rent: "RentState"
    bundu: Any
    house: Any
    progression: "Progression"
    delivery: "DeliveryState"
    cooking: Any
    learned_recipes: set[str]
    active_diseases: dict[int, list[Any]]

    # Spesa/delivery state
    spesa_cart: dict[str, int]
    spesa_last_sel: int
    person_spesa: dict[str, Any]
    pending_deliveries: list["DeliveryState"]

    # Lottery state
    lottery_input_buffer: str
    lottery_input_mode: bool
    lottery_current_selection: int
    dieci_input_buffer: str
    dieci_input_mode: bool
    dieci_current_selection: int
    dieci_numbers: list[int]
    dieci_pending_stake: int

    # TV/streaming state
    tv_cooking_show_today_shown: bool
    streamplus_active: bool
    ludopatici_last_day: int

    # Tooltip state
    tooltip_object_id: int | None
    tooltip_alpha: int

    # Recipe/cooking state
    _recipe_selector_state: dict[str, Any] | None
    _temp_cooked_item: Any

    # Pause state
    pause_sel: int

    # NPC dialogue state
    active_npc_dialogue: dict[str, Any] | None

    # Menu offset tracking
    dieci_input_buffer_offset: int
    lottery_input_buffer_offset: int

    # Misc attributes
    _mods: Any
    events: list[Any]

    # Cooking system methods/attributes (stub duck-typing)
    can_cook_recipe: Any
    can_cook_with_inventory: Any
    check_recipe_ingredients: Any
    consume_ingredients: Any
    cook_on_stove: Any
    cook_pan_item: Any
    cook_recipe: Any
    cook_with_selected_ingredients: Any
    count_ingredient: Any
    count_ingredient_in_inventory: Any
    count_ingredient_in_storage: Any
    eat_food_item: Any
    food_relief: Any
    get_missing_ingredients: Any

    def recipe_ingredients_selector(self, recipe_name: str) -> None: ...

    # NPC/Delivery methods
    attempt_steal_from_person_spesa: Any
    organize_spesa_minigame: Any

    # Events/Proximity check
    _check_proximity_dialogues: Any

    def _check_stats_gated_events(self) -> None: ...

    # Rect methods (delegate to room)
    x: int
    y: int
    w: int
    h: int

    # Voice method
    voice: Any

    # Constants (UI)
    CHAR_BOB_FREQUENCY: float
    CHAR_BOB_AMPLITUDE: float

    # Dynamic UI callbacks / phone handlers assigned at runtime
    def open_phone_bank(self) -> Any: ...
    def open_phone_news(self) -> Any: ...
    def open_phone_saves(self) -> Any: ...
    def open_phone_inventory(self) -> Any: ...
    def open_phone_order_menu(self) -> Any: ...
    def open_phone_altro_menu(self) -> Any: ...
    def open_phone_spesa_menu(self) -> Any: ...
    def inspect_item(self, idx: int) -> Any: ...
    def show_news_menu(self) -> Any: ...
    def show_news_viewer(self, news_type: str = "general") -> Any: ...
    def show_affari_tuoi_channel(self) -> None: ...

    # ==================
    # Core methods
    # ==================
    def _animate_idle(self, dt: float) -> None: ...

    def queue_popup(
        self, title: str, lines: list[str], choices: list[Any] | None = None
    ) -> None: ...
    def _render(self) -> None: ...
    def _update_animation(self, dt: float) -> None: ...
    def _update_dialogue_fade(self, dt: float) -> None: ...
    def _update_tooltip(self, dt: float) -> None: ...
    def _try_move(self, dx: int, dy: int) -> None: ...
    def _save_persistent(self) -> None: ...
    def say(self, speaker: str, lines: list[str], choices: list[Any] | None = None) -> None: ...
    def say_fede(self, text: str, choices: list[Any] | None = None) -> None: ...
    def generate_daily_news(self) -> tuple[str, float]: ...
    def check_draw_time(self) -> bool: ...

    # Allow dynamic attribute access to reduce attr-defined errors while
    # the Protocol evolves. Mypy will treat attribute lookups as Any.
    def __getattr__(self, name: str) -> Any: ...


# Provide a convenient alias `Game` so modules that import "Game" from
# `main` or reference it in TYPE_CHECKING can instead refer to this
# protocol when performing static analysis.
Game = GameProtocol
