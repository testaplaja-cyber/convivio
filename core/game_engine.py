"""Game engine: core orchestration, game loop, and state management."""

import logging
from pathlib import Path
import random
from typing import TYPE_CHECKING, Any, cast

if TYPE_CHECKING:
    from audio_manager import AudioManager
    from systems.cooking import CookingSystem

from typing import Any as _Any

import pygame

from config import (
    DAILY_MEALS_REQUIRED,
    DAILY_SLEEP_REQUIRED_HOURS,
    EVENT_CHECK_MAX_REAL_SECONDS,
    EVENT_CHECK_MIN_REAL_SECONDS,
)
from core.intent_router import IntentRouter
from core.resource_manager import ResourceManager
from core.systems_registry import SystemsRegistry
from data_food import RECIPES

# Import meta (level/character) models from models package
from models.archetypes import compute_archetype

# Import character models from models package
from models.character import Federica, Item

# Import game events models from models package
from models.game_events import Choice, DeliveryState, Dialogue

# Import game state models from models package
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
    clamp,
)
from models.meta import LEVELS, generate_random_roommates
from systems.dialogue_system import DialogueSystem
from systems.events_system_extended import event_system as extended_event_system
from systems.social_system import SocialSystem

logger = logging.getLogger(__name__)


# =========================================================
# CONFIG - CORE CONSTANTS (kept minimal here; consider centralizing)
# =========================================================
FPS = 60


class GameEngine:
    """Core game orchestration, state management, and rendering."""

    def __init__(self, selected_level: int = 3):
        """
        Initialize the game. Keep constructor focused and delegate heavy work
        to helper methods for testability and clearer structure.
        """
        logging.basicConfig(level=logging.INFO)

        pygame.init()

        # Validate level
        if selected_level < 1 or selected_level > 10:
            selected_level = 3

        self.selected_level = selected_level
        self.current_level = LEVELS[selected_level - 1]

        # Try init audio but warn on failure instead of silencing
        try:
            pygame.mixer.init()
        except Exception:
            logger.exception("Audio init failed, continuing without audio", exc_info=True)
        # Create a safe, disabled audio manager by default (avoids AttributeError
        # when audio subsystem is not available). Systems may replace this
        # with an enabled AudioManager later if desired.
        self.audio_manager: AudioManager | None = None
        try:
            from audio_manager import AudioManager as _AudioManager

            self.audio_manager = _AudioManager(enabled=False)
        except Exception:
            self.audio_manager = None

        pygame.display.set_caption(
            f"Convivio - Livello {self.selected_level}: {self.current_level.location_name}"
        )

        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.W, self.H = self.screen.get_size()
        self.clock = pygame.time.Clock()

        # initialize states
        self.bank = BankState()
        self.rent = RentState()
        self.bundu = BunduState()
        self.lottery = LotteryState()
        self.news = NewsState()

        # Resource manager for images
        self.rm = ResourceManager(assets_root=Path("assets"))

        # Intent-based architecture
        self.systems_registry = SystemsRegistry()
        self.intent_router = IntentRouter(self)

        # initialize subsystems and assets
        self.init_state()
        self.init_systems()
        self.load_assets()

    def init_state(self) -> None:
        """Initialize gameplay state and protagonist data."""
        # State
        protagonist = self.current_level.protagonist
        self.fede = Federica(name=protagonist.name)
        self.fede.job = protagonist.job
        self.fede.personality = protagonist.personality_trait
        self.fede.favorite_team = protagonist.favorite_team
        self.fede.traits = list(protagonist.traits)
        self.fede.milano = dict(protagonist.milano)
        self.fede.archetype = compute_archetype(self.fede.traits, self.fede.milano)
        # ensure basic milano profile values exist
        for k in ("M", "I", "L", "A", "N", "O"):
            self.fede.milano.setdefault(k, 1)

        # set money
        self.bank.saldo = protagonist.initial_money

        # roommates
        self.roommates = self.current_level.roommates
        if not self.roommates and self.current_level.num_roommates > 0:
            self.roommates = generate_random_roommates(self.current_level.num_roommates)

        # wallets
        self.person_wallets: dict[str, float] = {}
        for rm in self.roommates:
            self.person_wallets[rm.name] = float(getattr(rm, "initial_money", 0.0) or 0.0)

        self.person_spesa: dict[str, list[tuple[str, int]]] = {rm.name: [] for rm in self.roommates}

        # Food states
        from models.food import (
            CookingState,
            FridgeState,
            PantryState,
            RareState,
            WeatherState,
            WindowState,
        )

        self.fridge = FridgeState()
        self.pantry = PantryState()

        self.timed_effects: list[TimedEffect] = []
        self.font = pygame.font.Font(None, 26)
        self.big = pygame.font.Font(None, 34)

        # room geometry
        WALL = 40
        self.room = pygame.Rect(WALL, WALL, self.W - 2 * WALL, self.H - 2 * WALL)

        margin = 50
        self.objects: list[dict[str, Any]] = [
            # ===== CUCINA (TOP-LEFT CORNER) =====
            {
                "id": "frigo",
                "rect": pygame.Rect(self.room.x + margin + 160, self.room.y + margin, 100, 140),
                "solid": True,
            },
            {
                "id": "dispensa",
                "rect": pygame.Rect(
                    self.room.x + margin + 160, self.room.y + margin + 160, 100, 120
                ),
                "solid": True,
            },
            {
                "id": "piano_cottura",
                "rect": pygame.Rect(self.room.x + margin + 280, self.room.y + margin, 100, 140),
                "solid": True,
            },
            # ===== BAGNO (TOP-RIGHT CORNER) =====
            {
                "id": "doccia",
                "rect": pygame.Rect(self.room.right - margin - 100, self.room.y + margin, 100, 120),
                "solid": True,
            },
            {
                "id": "gabinetto",
                "rect": pygame.Rect(
                    self.room.right - margin - 100, self.room.y + margin + 140, 100, 100
                ),
                "solid": True,
            },
            {
                "id": "lavandino",
                "rect": pygame.Rect(self.room.right - margin - 220, self.room.y + margin, 110, 80),
                "solid": True,
            },
            # ===== CAMERA (BOTTOM-LEFT CORNER) =====
            {
                "id": "letto",
                "rect": pygame.Rect(
                    self.room.x + margin, self.room.bottom - margin - 110, 320, 110
                ),
                "solid": True,
            },
            {
                "id": "finestra",
                "rect": pygame.Rect(self.room.centerx - 150, self.room.y + 5, 300, 80),
                "solid": False,
            },
            # ===== ZONA TV/SOGGIORNO (BOTTOM-RIGHT CORNER) =====
            {
                "id": "tv",
                "rect": pygame.Rect(self.room.right - margin - 200, self.room.bottom - 90, 190, 90),
                "solid": False,
            },
            {
                "id": "divano",
                "rect": pygame.Rect(
                    self.room.right - margin - 280,
                    self.room.bottom - margin - 220,
                    280,
                    100,
                ),
                "solid": True,
            },
            # ===== CENTRO (SEMPRE LIBERO PER CORRIDOI) =====
            {
                "id": "tavolo",
                "rect": pygame.Rect(self.room.centerx - 100, self.room.centery - 70, 200, 140),
                "solid": True,
            },
            {
                "id": "borsa",
                "rect": pygame.Rect(self.room.centerx + 120, self.room.centery - 50, 100, 80),
                "solid": False,
            },
            # ===== INGRESSO (RIGHT EDGE) =====
            {
                "id": "porta",
                "rect": pygame.Rect(
                    self.room.right - margin - 70, self.room.centery - 100, 70, 200
                ),
                "solid": False,
            },
        ]
        # note: additional state initialization (spawn, timers, etc.) happens
        # in `load_assets` once image sizes are available.
        # Dieci e Lotto - selezione manuale numeri
        self.dieci_input_buffer: str = ""
        self.dieci_input_mode: bool = False
        self.dieci_current_selection: int = 0
        self.dieci_numbers: list[int] = []
        self.dieci_pending_stake: int = 0

        # TV cooking show tracking (11:00-12:00)
        self.tv_cooking_show_today_shown: bool = False

        # Pause state
        self.paused = False
        self.pause_sel: int = 0  # 0=Riprendi, 1=Esci

        # Inventario e oggetti del mondo
        self.world_items: list[Item] = []
        self._init_world_items()

        # Persistent/load and runtime init
        self.house = HouseState()
        self.time = TimeState()
        self.progression = Progression()

        self.dialogue = Dialogue()
        self.delivery = DeliveryState()
        self.pending_deliveries: list[DeliveryState] = []

        # Window/weather/rare/cooking states
        self.window = WindowState()
        self.weather = WeatherState()
        self.rare = RareState()
        self.cooking = CookingState()

        self.spesa_cart: dict[str, int] = {}
        self.spesa_last_sel: int = 0

        all_recipes = list(RECIPES.keys())
        self.learned_recipes: set[str] = set(random.sample(all_recipes, min(2, len(all_recipes))))

        self.lottery_input_buffer: str = ""
        self.lottery_input_mode: bool = False
        self.lottery_current_selection: int = 0

        self._load_persistent()
        # seed storage if empty (time initialized above)
        try:
            self.fridge.seed_if_empty(self.time.minutes)
            self.pantry.seed_if_empty(self.time.minutes)
        except Exception:
            logger.exception("Seeding storage failed", exc_info=True)

        # Runtime
        self.running = True  # Flag per controllare il loop principale
        self.real_elapsed = 0.0
        self.popup_queue: list[tuple[str, list[str], list[Choice]]] = []

        self.blackout_timer = 0.0

        self.event_cooldown = 0.0
        self.next_event_check = random.uniform(
            EVENT_CHECK_MIN_REAL_SECONDS, EVENT_CHECK_MAX_REAL_SECONDS
        )

        self.extended_event_timer = 0.0
        self.next_extended_event_check = random.uniform(
            EVENT_CHECK_MIN_REAL_SECONDS, EVENT_CHECK_MAX_REAL_SECONDS
        )

        self.events = self._build_events()

        # Initialize cooking system (will be set by Game subclass)
        self.cooking_system: CookingSystem | None = None

        self._intro()

    def init_systems(self) -> None:
        """Initialize external subsystems and handlers with graceful fallbacks."""
        try:
            from handlers.lottery_handler import LotteryHandler
            from handlers.menu_handler import MenuHandler
            from handlers.news_handler import NewsHandler
            from models.gym import GymSystem
            from models.hospital import HospitalSystem
            from systems.affari_tuoi import AffariTuoiSystem
            from systems.cooking import CookingSystem
            from systems.delivery import DeliverySystem
            from systems.events import EventsSystem
            from systems.health import HealthSystem
            from systems.house import HouseSystem
            from systems.needs import NeedsSystem
            from systems.news import NewsSystem
            from systems.npc import NPCSystem
            from systems.weather import WeatherSystem

            self.menu_handler = MenuHandler(self)  # type: ignore[arg-type]
            self.news_system = NewsSystem()
            self.news_handler = NewsHandler(self)  # type: ignore[arg-type]
            self.lottery_handler = LotteryHandler(self)  # type: ignore[arg-type]
            self.delivery_system = DeliverySystem(self)  # type: ignore[arg-type]
            self.delivery_handler = self.delivery_system
            self.house_system = HouseSystem(self)  # type: ignore[arg-type]
            self.cooking_system = CookingSystem(cast(_Any, self))
            # Systems expect a Game-like object; cast to Any to satisfy differing annotations
            self.needs_system = NeedsSystem(cast(_Any, self))
            self.weather_system = WeatherSystem(cast(_Any, self))
            self.events_system = EventsSystem(cast(_Any, self))
            self.health_system = HealthSystem(cast(_Any, self))
            self.gym_system = GymSystem(game=cast(_Any, self))
            self.hospital_system = HospitalSystem(game=cast(_Any, self))
            self.npc_system = NPCSystem(cast(_Any, self))
            self.affari_tuoi_system = AffariTuoiSystem(game=cast(_Any, self))

            # Social and dialogue
            self.social_system = SocialSystem()
            self.dialogue_system = DialogueSystem()
            self.extended_events = extended_event_system

            # Register systems with systems_registry for Intent-based updates
            self.systems_registry.register("delivery", self.delivery_system, priority=10)
            self.systems_registry.register("house", self.house_system, priority=20)
            self.systems_registry.register("cooking", self.cooking_system, priority=25)
            self.systems_registry.register("needs", self.needs_system, priority=30)
            self.systems_registry.register("weather", self.weather_system, priority=40)
            self.systems_registry.register("events", self.events_system, priority=50)
            self.systems_registry.register("health", self.health_system, priority=60)
            # Register NPC system so it receives Intent-based updates (Phase 7G)
            self.systems_registry.register("npc", self.npc_system, priority=70)

        except Exception as e:
            logger.exception("Failed to initialize some subsystems: %s", e, exc_info=True)

    def load_assets(self) -> None:
        """Load images via ResourceManager and compute spawn rects that depend on sizes."""
        self.assets: dict[str, pygame.Surface | None] = {}
        try:
            self.assets["federica_front"] = self.rm.load_image("federica_front.png", scale=0.12)
            self.assets["federica_left"] = self.rm.load_image("federica_left.png", scale=0.12)
            self.assets["federica_right"] = self.rm.load_image("federica_right.png", scale=0.12)
            self.assets["federica_back"] = self.rm.load_image("federica_back.png", scale=0.12)
        except Exception as e:
            logger.exception("Asset loading encountered an error: %s", e, exc_info=True)

        # compute spawn rect using available asset size or fallback
        front = self.assets.get("federica_front")
        if front:
            try:
                fw, fh = front.get_size()
            except Exception as e:
                logger.debug(
                    "Failed to get federica_front size, using fallback: %s", e, exc_info=True
                )
                fw, fh = 64, 64
        else:
            fw, fh = 64, 64

        center_x = self.room.centerx - fw // 2
        center_y = self.room.centery - fh // 2
        spawn_rect = pygame.Rect(center_x, center_y, fw, fh)

        coll = any(o.get("solid") and spawn_rect.colliderect(o["rect"]) for o in self.objects)
        if coll:
            # Find alternative spawn location
            spawn_rect = pygame.Rect(0, 0, 0, 0)  # Placeholder that will be replaced
            padding = 20
            for yy in range(self.room.y + padding, self.room.bottom - fh - padding, 60):
                for xx in range(self.room.x + padding, self.room.right - fw - padding, 60):
                    candidate = pygame.Rect(xx, yy, fw, fh)
                    if not any(
                        o.get("solid") and candidate.colliderect(o["rect"]) for o in self.objects
                    ):
                        spawn_rect = candidate
                        break
                if spawn_rect:
                    break

        if spawn_rect is None:
            spawn_rect = pygame.Rect(self.room.centerx - fw // 2, self.room.y + 250, fw, fh)

        self.fede.body = spawn_rect

        # Initialize NPCs after assets are loaded
        if hasattr(self, "npc_system"):
            try:
                self.npc_system.initialize_npcs()
            except Exception:
                logger.exception("NPC initialization failed", exc_info=True)

    def add_timed_effect(self, effect: TimedEffect) -> None:
        """Aggiunge o rinnova un effetto temporaneo.

        Args:
            effect: Effetto temporaneo da applicare.
        """
        for existing in self.timed_effects:
            if existing.effect_id == effect.effect_id:
                existing.remaining_minutes = max(
                    existing.remaining_minutes, effect.remaining_minutes
                )
                existing.hunger_drift_per_min = effect.hunger_drift_per_min
                existing.sleep_drift_per_min = effect.sleep_drift_per_min
                existing.frustrazione_drift_per_min = effect.frustrazione_drift_per_min
                existing.expire_frustrazione = effect.expire_frustrazione
                existing.label = effect.label
                return
        self.timed_effects.append(effect)

    def apply_timed_effects(self, dt_game_minutes: float) -> None:
        """Applica e aggiorna gli effetti temporanei attivi.

        Args:
            dt_game_minutes: Delta time in game minutes.
        """
        if not self.timed_effects:
            return

        expired: list[TimedEffect] = []
        for effect in self.timed_effects:
            if effect.hunger_drift_per_min != 0.0:
                self.fede.needs.meals_today = clamp(
                    self.fede.needs.meals_today + effect.hunger_drift_per_min * dt_game_minutes,
                    0.0,
                    DAILY_MEALS_REQUIRED,
                )
            if effect.sleep_drift_per_min != 0.0:
                self.fede.needs.sleep_today_hours = clamp(
                    self.fede.needs.sleep_today_hours
                    + effect.sleep_drift_per_min * dt_game_minutes,
                    0.0,
                    DAILY_SLEEP_REQUIRED_HOURS,
                )
            if effect.frustrazione_drift_per_min != 0.0:
                self.fede.add_frustrazione(effect.frustrazione_drift_per_min * dt_game_minutes)

            effect.remaining_minutes -= dt_game_minutes
            if effect.remaining_minutes <= 0:
                expired.append(effect)

        for effect in expired:
            self.timed_effects.remove(effect)
            if effect.expire_frustrazione != 0.0:
                self.fede.add_frustrazione(effect.expire_frustrazione)

    def _init_world_items(self) -> None:
        """Inizializza gli oggetti nel mondo"""
        tavolo = next((o for o in self.objects if o["id"] == "tavolo"), None)
        if not tavolo:
            return
        wallet = Item(
            "Portafoglio",
            "wallet",
            "Contiene la carta d'identità",
            False,
            pygame.Rect(tavolo["rect"].x + 30, tavolo["rect"].y + 10, 40, 20),
        )
        keys = Item(
            "Chiavi di casa",
            "keys",
            "Le chiavi di casa",
            False,
            pygame.Rect(tavolo["rect"].x + 120, tavolo["rect"].y + 15, 30, 15),
        )
        self.world_items = [wallet, keys]

    def _take_item(self, item: Item) -> None:
        """Prende un oggetto dal tavolo e lo mette in inventario"""
        if item.in_inventory:
            return
        item.in_inventory = True
        self.fede.inventory.append(item)
        self.say_fede(f"Prendo {item.name.lower()}", [Choice("Chiudi", "CLOSE")])

    # ========== STUB METHODS - TO BE IMPLEMENTED ==========
    # These methods are called by __init__ but are implemented in Game class in main.py
    # NOTA: Per mantenere coerenza con il resto del refactoring:
    # - FASE 1-6 hanno estratto solo dataclasses (models/)
    # - FASE 7A ha estratto solo __init__ (core/game_engine.py)
    # - Game class in main.py eredita da GameEngine e mantiene tutta la logica di gioco
    # - FASE 7B+ estrarranno game loop methods (run, update, render) quando ready

    def _load_persistent(self) -> None:
        """Load persistent game state. To be implemented in Game class."""
        pass

    def _build_events(self) -> list:
        """Build game events. To be implemented in Game class."""
        return []

    def _intro(self) -> None:
        """Show intro dialogue. To be implemented in Game class."""
        pass

    def say_fede(self, text: str, choices: list[Choice]) -> None:
        """Show dialogue. To be implemented in Game class."""
        pass
