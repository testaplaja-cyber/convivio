import math
import random
import sys
from typing import Any

import pygame
import logging

# Configure unified logging early
import logger as logcfg
logcfg.configure_python_logging()

# Module logger
logger = logging.getLogger(__name__)

# Import AudioManager
from audio_manager import SOUND_DEFINITIONS, AudioManager

# Import colors and constants from config
from config import (
    BG,
    DAILY_MEALS_REQUIRED,
    DAILY_SLEEP_REQUIRED_HOURS,
    DAYS,
    DIM,
    DOOR_COL,
    FPS,
    GAME_MINUTES_PER_REAL_SECOND,
    MUTED,
    OBJ_PASS,
    OBJ_SOLID,
    PANEL,
    REAL_SECONDS_PER_GAME_MINUTE,
    ROOM_COL,
    SHOWER_COL,
    TABLE_CLEAN,
    TABLE_CRUST,
    TABLE_DIRTY,
    TEXT,
    WC_COL,
    WINDOW_COL,
)

# Import GameEngine from core
from core.game_engine import GameEngine
from core.intent_router import IntentRouter
from core.systems_registry import SystemsRegistry
from data_food import (
    ALTRO_EFFECTS,
    ALTRO_MENU,
    FOOD_STORAGE_LOCATIONS,
    INGREDIENT_ABBR,
    RAW_EDIBLE_INGREDIENTS,
    RECIPES,
)

# Import handlers
from handlers.menu_handler import MenuHandler

# Import character models from models package
from models.character import Item

# Import food system and environment models from models package
from models.food import FoodItem

# Import game state models from models package
# Import game events models from models package
from models.game_events import Choice, EventContext, GameEvent
from models.game_state import TimedEffect

# Import meta (level/character) models from models package
from models.meta import LEVELS, Character, Level

# Import utility functions from models package
from models.utils import (
    calculate_recipe_nutrition,
    clamp,
    fmt_time,
    is_night,
    load_from_slot,
    load_save,
    save_state,
    save_to_slot,
)

# Import systems
from systems.affari_tuoi import AffariTuoiSystem
from systems.cooking import CookingSystem
from systems.dialogue_system import DialogueSystem
from systems.events_system_extended import StatsGatedEventSystem
from systems.npc import NPCSystem
from systems.social_menu import SocialMenu
from systems.social_system import ConvivenzaLevel, SocialSystem, convivenza_from_score
from systems.social_ui import SocialUI
from ui.phone_controller import PhoneController
from utils import weighted_choice

# =========================================================
# CONFIG CONTINUED (imports from config.py above)
# =========================================================
DELIVERY_MEAN_REAL_SECONDS = 4.0
DELIVERY_MIN_REAL_SECONDS = 2.0
DELIVERY_MAX_REAL_SECONDS = 12.0

DELIVERY_WAIT_GAME_MINUTES = 10.0
DELIVERY_WAIT_REAL_SECONDS = DELIVERY_WAIT_GAME_MINUTES * REAL_SECONDS_PER_GAME_MINUTE  # 30s real

DELIVERY_FEE_MIN = 10.0
DELIVERY_FEE_MAX = 15.0

# Food quality model
# 0=low, 1=mid, 2=high. Effective quality decays over time, slower in fridge.
FOOD_DECAY_MINUTES_PER_QUALITY = 220.0
FOOD_DECAY_FRIDGE_MULT = 0.38
FOOD_DECAY_WRONG_LOCATION_MULT = 3.0  # 3x faster decay if stored in wrong place

# Events
EVENT_CHECK_MIN_REAL_SECONDS = 30.0
EVENT_CHECK_MAX_REAL_SECONDS = 60.0
EVENT_COOLDOWN_REAL_SECONDS = 60.0
EVENT_BASE_PROB_DAY = 0.22
EVENT_BASE_PROB_NIGHT = 0.30

FORCED_EVENT_EVERY_GAME_HOURS = 5
FORCED_EVENT_EVERY_GAME_MINUTES = FORCED_EVENT_EVERY_GAME_HOURS * 60  # 300

# News
NEWS_CHECK_FREQUENCY_MINUTES = 120  # Check for new articles every game-time hours
SPORTS_NEWS_WEEKEND_PROB = 0.50  # 50% chance of sports news on weekend
MILAN_MOOD_WIN = 0.15  # +15% morale reduction (negative frustration)
MILAN_MOOD_LOSS = -0.15  # -15% morale (positive frustration)
MILAN_MOOD_DRAW = 0.05  # ±5% random

# Lottery
LOTTERY_TICKET_COST = 3.0
LOTTERY_NUMBERS_COUNT = 6
LOTTERY_DRAW_DAYS = [0, 2, 4]  # Lunedì, Mercoledì, Venerdì
LOTTERY_DRAW_HOUR = 20  # Ora estrazione (game time)
LOTTERY_WINNINGS = {
    4: 650.0,
    5: 8000.0,
    6: 1000000.0,  # Win finale - livello completato
}

# House dirt / escalation (tavolo)
DIRT_TICK_REAL_SECONDS = 45.0
PASSIVE_FRU_DIRTY = 0.01
PASSIVE_FRU_CRUST = 0.03

# Weather / window
WEATHER_CHANGE_MIN_GAME_MIN = 180
WEATHER_CHANGE_MAX_GAME_MIN = 360

# Save
SAVE_PATH = "save_state.json"

# =========================================================
# UI LAYOUT CONSTANTS
# =========================================================
# NOTE: UI magic numbers extracted to constants for easier layout adjustments
# These constants control menu spacing, dialogue panels, character animation,
# and overlay effects. Adjust these values to change the UI layout systematically.

# Object tooltips
OBJECT_TOOLTIPS = {
    "frigo": "Frigorifero - Conserva il cibo",
    "dispensa": "Dispensa - Ingredienti secchi",
    "piano_cottura": "Piano cottura - Cucina i piatti",
    "doccia": "Doccia - Pulisci l'igiene",
    "gabinetto": "Gabinetto - Usa il bagno",
    "lavandino": "Lavandino - Lava le mani",
    "letto": "Letto - Dormi qui",
    "finestra": "Finestra - Guarda fuori",
    "tv": "TV - Guarda la televisione",
    "divano": "Divano - Rilassati",
    "tavolo": "Tavolo - Mangia qui",
    "borsa": "Borsa - Contiene gli ingredienti consegnati",
    "porta": "Porta - Esci dalla casa",
}
MENU_PADDING = 30  # Padding inside menu rectangles
MENU_MARGIN_TOP = 50  # Top margin for menu elements
MENU_WIDTH_OFFSET = 60  # Width reduction for menu rectangles
MENU_HEIGHT_OFFSET = 100  # Height reduction for menu rectangles
DIALOGUE_PANEL_HEIGHT = 200  # Height of dialogue panel at bottom
DIALOGUE_PADDING = 20  # Padding inside dialogue panel
CHAR_SPRITE_SIZE = 64  # Character sprite dimensions (square)
CHAR_BOB_AMPLITUDE = 3  # Pixels for idle bobbing animation
CHAR_BOB_FREQUENCY = 0.5  # Hz for idle bobbing
UI_FONT_SIZE_SMALL = 14  # Small UI text
UI_FONT_SIZE_MEDIUM = 18  # Medium UI text
UI_FONT_SIZE_LARGE = 24  # Large UI text (titles)
# NIGHT/BLACKOUT constants
NIGHT_OVERLAY_ALPHA = 90  # Transparency for night overlay
BLACKOUT_OVERLAY_ALPHA = 150  # Transparency for blackout overlay

# Protagonist and roommate definitions are centralized in `models.meta`.
# Local duplicate `ROOMMATES_LEVEL_*` and `PROTAGONIST_LEVEL_*` definitions
# were removed to keep `main.py` slim and canonicalize data access.

# =========================================================
# HELPER FUNCTIONS (extracted to models.utils)
# =========================================================
# GAME - Now inherits from GameEngine in core/
# =========================================================
class Game(GameEngine):
    """Game class: wrapper around GameEngine with all game methods.

    FASE 7 REFACTORING: Core initialization and orchestration moved to GameEngine.
    Game now inherits from GameEngine and maintains backward compatibility.
    """

    def __init__(self, selected_level: int = 3):
        """
        Inizializza il gioco con il livello selezionato.
        selected_level: numero del livello (1-10), default 3 (Federica)
        """
        # PHASE A: Config validation (first thing on startup)
        from config_validator import validate_config

        validate_config()

        # PHASE A: Logger is now available via module functions
        from logger import log_info

        log_info("Game", "Game initialization starting...")

        # Delegate all initialization to GameEngine
        super().__init__(selected_level)

        # NEW: Initialize Intent-based architecture components (Phase 6)
        self.phone_controller = PhoneController(self)
        self.systems_registry = SystemsRegistry()
        self.intent_router = IntentRouter(self)

        # Initialize audio system
        self.audio_manager = AudioManager(enabled=True)
        self._init_audio()

        # PHASE A: Initialize SaveManager
        from save_manager import SaveManager

        self.save_manager = SaveManager()

        # Initialize cooking system
        self.cooking_system = CookingSystem(self)

        # Initialize NPC system
        self.npc_system = NPCSystem(self)
        self.npc_system.initialize_npcs()

        # Initialize Affari Tuoi system
        self.affari_tuoi_system = AffariTuoiSystem(self)

        # Initialize Social System (NEW: Phase 4 - Social Ecosystem Integration)
        self.social_system = SocialSystem()

        # Initialize Dialogue System (NEW: Phase 4 Part 2 - Dialogue Integration)
        self.dialogue_system = DialogueSystem()

        # Initialize Extended Events System (NEW: Phase 4 Part 3 - Event System Integration)
        self.extended_events = StatsGatedEventSystem()
        self.last_event_check_hour = 0  # Track last hour we checked for events

        # Ludopatici L4: tracciamento schedine giornaliere
        self.ludopatici_last_day = -1

        # Initialize Seasonal Disease System (automatic disease triggering)
        from systems.events_system_extended import SeasonalDiseaseSystem

        self.seasonal_disease_system = SeasonalDiseaseSystem(self)

        # Initialize Social UI (NEW: Phase 7 - UI Display)
        small_font = pygame.font.Font(None, UI_FONT_SIZE_SMALL)
        self.social_ui = SocialUI(font=self.font, small_font=small_font)

        # Initialize Social Menu (NEW: Social Interaction System)
        self.social_menu = SocialMenu(font=self.font)
        self.nearby_npc: str | None = None  # Nome NPC vicino

        # Initialize StreamPlus subscription (streaming service)
        self.streamplus_active = False

        # Initialize Menu Handler (REFACTORING FASE 1)
        self.menu_handler = MenuHandler(self)

        # Register all systems after they've been created above
        self._register_systems()

    def _init_audio(self) -> None:
        """Carica tutti i file audio del gioco."""
        for sound_name, filepath in SOUND_DEFINITIONS.items():
            self.audio_manager.load_sound(sound_name, filepath)

        # Initialize tooltip state
        self.tooltip_object_id: str | None = None  # Currently hovered object
        self.tooltip_alpha: int = 0  # Fade animation for tooltip

    def _register_systems(self) -> None:
        """Register all game systems with the registry in priority order.

        Each system is registered with a priority value that determines
        execution order in the update loop. Lower values execute first.
        """
        # Time system (always first, drives everything)
        if getattr(self, "time_system", None) is not None:
            self.systems_registry.register("time", self.time_system, priority=10)

        # Weather system (depends on time)
        if getattr(self, "weather_system", None) is not None:
            self.systems_registry.register("weather", self.weather_system, priority=20)

        # House system (environment updates)
        if getattr(self, "house_system", None) is not None:
            self.systems_registry.register("house", self.house_system, priority=30)

        # Needs system (character state)
        if getattr(self, "needs_system", None) is not None:
            self.systems_registry.register("needs", self.needs_system, priority=40)

        # Health system (depends on needs)
        if getattr(self, "health_system", None) is not None:
            self.systems_registry.register("health", self.health_system, priority=45)

        # Delivery system (food management)
        if getattr(self, "delivery_system", None) is not None:
            self.systems_registry.register("delivery", self.delivery_system, priority=50)

        # Cooking system
        if getattr(self, "cooking_system", None) is not None:
            self.systems_registry.register("cooking", self.cooking_system, priority=60)

        # News system (generates events)
        if getattr(self, "news_system", None) is not None:
            self.systems_registry.register("news", self.news_system, priority=70)

        # Lottery system
        if getattr(self, "lottery_system", None) is not None:
            self.systems_registry.register("lottery", self.lottery_system, priority=75)

        # Social system (relationships, convivenza, factions) - PHASE 4
        if getattr(self, "social_system", None) is not None:
            self.systems_registry.register("social", self.social_system, priority=78)

        # Dialogue system (stats-gated, context-aware conversations) - PHASE 4 PART 2
        if getattr(self, "dialogue_system", None) is not None:
            self.systems_registry.register("dialogue", self.dialogue_system, priority=79)

        # Extended events system (stats/traits gated random events) - PHASE 4 PART 3
        if getattr(self, "extended_events", None) is not None:
            self.systems_registry.register("events_extended", self.extended_events, priority=80)

        # Seasonal disease system (automatic disease triggering)
        if getattr(self, "seasonal_disease_system", None) is not None:
            self.systems_registry.register(
                "seasonal_diseases", self.seasonal_disease_system, priority=81
            )

        # NPC system (character interactions)
        if getattr(self, "npc_system", None) is not None:
            self.systems_registry.register("npc", self.npc_system, priority=82)

        # Affari Tuoi system (game logic)
        if getattr(self, "affari_tuoi_system", None) is not None:
            self.systems_registry.register("affari_tuoi", self.affari_tuoi_system, priority=85)

        # Events system (processes accumulated intents)
        if getattr(self, "events_system", None) is not None:
            self.systems_registry.register("events", self.events_system, priority=90)

    def run_with_intents(self, frames: int = 1, dt: float = 1.0) -> list:
        """Run a lightweight intent-driven loop for `frames` iterations.

        This method is a backward-compatible shim used by tests to exercise
        the new Intent-based flow without launching the full game loop.

        Args:
            frames: Number of update frames to run (default: 1)
            dt: Delta time passed to systems (game minutes or unit expected by systems)

        Returns:
            List of Intent objects produced during the run.
        """
        produced = []
        for _ in range(max(1, int(frames))):
            try:
                intents = self.systems_registry.update_all(state=self, dt=dt)
                if intents:
                    produced.extend(intents)
                    # Route intents through the IntentRouter if available
                    if hasattr(self, "intent_router") and self.intent_router:
                        try:
                            self.intent_router.apply_batch(intents)
                        except Exception as e:
                            logger.exception("IntentRouter.apply_batch failed: %s", e, exc_info=True)
            except Exception as e:
                # Don't raise from this shim; tests expect a simple call
                logger.exception("run_with_intents encountered an exception: %s", e, exc_info=True)

        return produced

    def _init_world_items(self):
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

    def _take_item(self, item: Item):
        """Prende un oggetto dal tavolo e lo mette in inventario"""
        if item.in_inventory:
            return
        item.in_inventory = True
        self.fede.inventory.append(item)
        self.say_fede(f"Prendo {item.name.lower()}", [Choice("Chiudi", "CLOSE")])

    def _check_stats_gated_events(self) -> None:
        """Check and trigger stats-gated random events (every game hour).

        Events trigger based on:
        - M.I.L.A.N.O. stats (e.g., High Nerbo avoids illness)
        - Traits (e.g., Gourmet gets culinary joy)
        - Frustration level
        - Time of day
        """
        current_hour = int(self.time.minutes // 60)

        # Only check once per hour
        if current_hour == self.last_event_check_hour:
            return

        self.last_event_check_hour = current_hour

        # Check if any event should trigger
        event = self.extended_events.check_events(
            character_name=self.fede.name,
            milano=self.fede.milano,
            traits=set(self.fede.traits),
            frustration=self.fede.needs.frustrazione,
            current_time_minute=self.time.minutes,
        )

        if not event:
            return

        # Execute event and apply consequences
        changes = self.extended_events.execute_event(
            event=event,
            character_name=self.fede.name,
            milano=self.fede.milano,
            game_state={"game": self},
        )

        # Apply stat changes
        for stat_name, delta in changes["stat_changes"].items():
            if stat_name == "fame":
                self.fede.needs.meals_today = max(0.0, self.fede.needs.meals_today + delta / 100.0)
            elif stat_name == "sonno":
                self.fede.needs.sleep_today_hours = max(
                    0.0, self.fede.needs.sleep_today_hours + delta / 100.0
                )

        # Apply frustration change
        if changes["frustration_delta"] != 0:
            self.fede.add_frustrazione(changes["frustration_delta"])

        # Apply money change
        if changes["money_delta"] != 0:
            self.bank.earn(changes["money_delta"], "Evento casuale")

        # Apply affinity changes
        for npc_name, affinity_delta in changes["affinity_changes"].items():
            if hasattr(self, "social_system") and self.social_system:
                self.social_system.state.modify_affinity(self.fede.name, npc_name, affinity_delta)

        # Show popup with event
        outcome = event.get_outcome(self.fede.milano)
        self.queue_popup(
            "Evento",
            [
                f"{event.name}",
                f"{outcome.description}",
            ],
        )

    def _check_proximity_dialogues(self) -> None:
        """Check proximity to NPCs and auto-trigger context-aware dialogues.

        Evaluates game state to determine dialogue context:
        - DIRTY_TABLE: table dirt > 30
        - FOOD_QUALITY: after eating (last meal quality)
        - GREETING: time-based (morning/evening)
        - CONFLICT: high frustration (> 60)
        """
        if not hasattr(self, "npc_system") or not hasattr(self, "dialogue_system"):
            return

        # Proximity threshold (in tiles)
        PROXIMITY_DISTANCE = 3.0

        # Determine current context from game state
        context = None
        if hasattr(self, "table") and self.table.dirt > 30:
            from systems.dialogue_system import DialogueContext

            context = DialogueContext.DIRTY_TABLE
        elif self.fede.needs.frustrazione > 60:
            from systems.dialogue_system import DialogueContext

            context = DialogueContext.CONFLICT
        elif int(self.time.minutes // 60) in (7, 8, 19, 20):  # Morning/evening
            from systems.dialogue_system import DialogueContext

            context = DialogueContext.GREETING
        else:
            return  # No active context

        # Check each NPC for proximity
        for npc_state in self.npc_system.npc_states:
            npc = npc_state.character

            # Calculate distance
            dx = self.fede.position[0] - npc.position[0]
            dy = self.fede.position[1] - npc.position[1]
            distance = (dx * dx + dy * dy) ** 0.5

            if distance > PROXIMITY_DISTANCE:
                continue

            # Get convivenza level
            convivenza = ConvivenzaLevel.CIVIL
            if hasattr(self, "social_system"):
                for edge in self.social_system.state.relationships.values():
                    if (
                        edge.person_a_name == self.fede.name and edge.person_b_name == npc.name
                    ) or (edge.person_a_name == npc.name and edge.person_b_name == self.fede.name):
                        convivenza = edge.convivenza
                        break

            # Try to get a dialogue
            dialogue = self.dialogue_system.get_dialogue(
                context=context,
                speaker_name=npc.name,
                speaker_milano=npc.milano,
                speaker_traits=npc.traits,
                convivenza=convivenza,
            )

            if dialogue:
                # Apply affinity changes with trait volatility
                if hasattr(self, "social_system") and dialogue.affinity_delta != 0:
                    from models.trait_effects import get_trait_effects

                    # Apply affinity_volatility (Emotiva: 1.8x swings)
                    volatility_mult = get_trait_effects(self.fede.traits, "affinity_volatility")
                    modified_affinity = dialogue.affinity_delta * volatility_mult

                    self.social_system.state.modify_affinity(
                        self.fede.name, npc.name, modified_affinity
                    )

                # Apply frustration change
                if dialogue.frustration_delta != 0:
                    self.fede.add_frustrazione(dialogue.frustration_delta)

                # Show dialogue popup
                self.queue_popup(
                    f"{npc.name}",
                    [dialogue.text],
                )

                # Set cooldown
                dialogue_id = f"{context.name}_{npc.name}"
                self.dialogue_system.trigger_dialogue(dialogue, dialogue_id, cooldown=50)

                # Only trigger one dialogue per frame
                break

    def _open_social_menu(self, npc_name: str) -> None:
        """Apre il menu di socializzazione con un NPC.

        Args:
            npc_name: Nome dell'NPC con cui interagire
        """
        # Ottieni livello convivenza attuale
        edge_key = f"{self.fede.name}-{npc_name}"
        convivenza_level = ConvivenzaLevel.CIVIL  # Default

        if hasattr(self, "social_system"):
            for edge in self.social_system.state.relationships.values():
                if (edge.person_a_name == self.fede.name and edge.person_b_name == npc_name) or (
                    edge.person_a_name == npc_name and edge.person_b_name == self.fede.name
                ):
                    convivenza_level = edge.convivenza
                    break

        # Prepara stats del player per check requisiti
        player_stats = {
            "multitasking": self.fede.milano.get("M", 1),
            "intuito": self.fede.milano.get("I", 1),
            "leadership": self.fede.milano.get("L", 1),
            "ambizione": self.fede.milano.get("A", 1),
            "nerbo": self.fede.milano.get("N", 1),
            "opportunismo": self.fede.milano.get("O", 1),
        }

        # Apri menu
        self.social_menu.open(npc_name, convivenza_level, player_stats)

    def _execute_social_action(self, action_config) -> None:
        """Esegue un'azione sociale selezionata dal menu.

        Args:
            action_config: SocialActionConfig dell'azione selezionata
        """
        from systems.social_menu import SocialAction

        npc_name = self.social_menu.target_npc_name
        if not npc_name:
            return

        # Determina successo (alcune azioni possono fallire)
        success = True
        if action_config.fail_dialogue:
            # Roll probabilità base convivenza
            import random

            edge_key = f"{self.fede.name}-{npc_name}"
            affinity = 50.0  # Default

            if hasattr(self, "social_system"):
                for edge in self.social_system.state.relationships.values():
                    if (
                        edge.person_a_name == self.fede.name and edge.person_b_name == npc_name
                    ) or (edge.person_a_name == npc_name and edge.person_b_name == self.fede.name):
                        affinity = edge.affinity_score
                        break

            # 50% base + affinity/2 (max 100%)
            success_chance = min(100, 50 + affinity / 2)
            success = random.random() * 100 < success_chance

        # Mostra dialogo risultato
        dialogue_text = action_config.success_dialogue if success else action_config.fail_dialogue
        self.say(npc_name, [dialogue_text], [Choice("Ok", "CLOSE")])

        # Applica effetti se successo
        if success and hasattr(self, "social_system"):
            # Build relationship key (alphabetically sorted)
            person_a = min(self.fede.name, npc_name)
            person_b = max(self.fede.name, npc_name)
            relationship_key = f"{person_a}:{person_b}"

            edge = self.social_system.state.relationships.get(relationship_key)
            if edge:
                # Calculate compatibility multiplier based on traits
                from models.archetypes import calculate_trait_compatibility
                from models.trait_effects import get_trait_effects

                # Get NPC character
                npc_character = None
                for roommate in self.roommates:
                    if roommate.name == npc_name:
                        npc_character = roommate
                        break

                # Base affinity change
                affinity_change = action_config.affinity_delta

                # Apply trait compatibility multiplier if NPC found
                if npc_character:
                    compatibility_modifier = calculate_trait_compatibility(
                        traits_a=self.fede.traits,
                        traits_b=npc_character.traits,
                        archetype_a=self.fede.archetype,
                        archetype_b=npc_character.archetype,
                    )

                    # Se compatibility_modifier è positivo (+2 per trait compatibile),
                    # le azioni positive hanno effetto amplificato
                    # Se negativo (-3 per trait incompatibile), l'effetto è ridotto
                    if affinity_change > 0:
                        # Azioni positive: amplifica se compatibili
                        multiplier = 1.0 + (compatibility_modifier * 0.05)  # +5% per ogni +1 compat
                    else:
                        # Azioni negative: amplificate se incompatibili
                        multiplier = 1.0 - (
                            compatibility_modifier * 0.05
                        )  # più danno se incompatibili

                    affinity_change *= max(0.5, min(2.0, multiplier))  # Clamp tra 0.5x e 2.0x

                # Apply affinity_volatility (Emotiva: 1.8x swings)
                volatility_mult = get_trait_effects(self.fede.traits, "affinity_volatility")
                affinity_change *= volatility_mult

                # Aggiorna affinity
                edge.affinity_score = max(0, min(100, edge.affinity_score + affinity_change))

                # Ricalcola convivenza level
                from systems.social_system import convivenza_from_score

                edge.convivenza = convivenza_from_score(edge.affinity_score)

            # Aggiorna frustration player
            self.fede.needs.frustrazione = max(
                0, min(100, self.fede.needs.frustrazione + action_config.frustration_delta)
            )

            # Azioni speciali
            if action_config.action == SocialAction.SHARE_MEAL:
                # Consuma cibo se disponibile
                self.fede.needs.fame = max(0, self.fede.needs.fame - 15)

            elif action_config.action == SocialAction.SHARE_RESOURCES:
                # Trasferisci denaro
                if self.bank.balance >= 50:
                    self.bank.balance -= 50
                    # NPC lo apprezza ancora di più
                    if edge:
                        edge.affinity_score = min(100, edge.affinity_score + 5)

    def _check_npc_want_talk(self) -> None:
        """Check se un NPC vicino vuole parlare e apri dialogo."""
        if not hasattr(self, "npc_system"):
            return

        for npc_state in self.npc_system.npc_states:
            if not npc_state.want_to_talk:
                continue

            # Check distanza
            distance = (
                (self.fede.body.centerx - npc_state.x) ** 2
                + (self.fede.body.centery - npc_state.y) ** 2
            ) ** 0.5

            if distance < 150:  # Raggio per dialogo NPC-initiated
                self._open_npc_dialogue(npc_state.character.name)
                npc_state.want_to_talk = False
                break

    def _open_npc_dialogue(self, npc_name: str) -> None:
        """Apre un dialogo iniziato dall'NPC con opzioni stats-gated dal DialogueSystem."""
        from systems.dialogue_system import DialogueContext

        # Find NPC character data
        npc_character = None
        for roommate in self.roommates:
            if roommate.name == npc_name:
                npc_character = roommate
                break

        if not npc_character:
            return

        # Get affinity score and convivenza level
        affinity = 50.0  # Default
        convivenza = None
        if hasattr(self, "social_system"):
            for edge in self.social_system.state.relationships.values():
                if (edge.person_a_name == self.fede.name and edge.person_b_name == npc_name) or (
                    edge.person_a_name == npc_name and edge.person_b_name == self.fede.name
                ):
                    affinity = edge.affinity_score
                    convivenza = edge.convivenza
                    break

        if convivenza is None:
            convivenza = convivenza_from_score(affinity)

        # Choose a random dialogue context for variety
        import random

        contexts = list(DialogueContext)
        context = random.choice(contexts)

        # Get matching dialogue from DialogueSystem
        if hasattr(self, "dialogue_system"):
            dialogue_option = self.dialogue_system.get_dialogue(
                context=context,
                speaker_name=npc_name,
                speaker_milano=npc_character.milano,
                speaker_traits=npc_character.traits,
                convivenza=convivenza,
            )
        else:
            dialogue_option = None

        # Fallback to simple dialogue if no match found
        if not dialogue_option:
            greeting = f"Ciao {self.fede.name}! Come stai?"
            dialogue_text = greeting
            affinity_delta = 0.0
            frustration_delta = 0.0
        else:
            dialogue_text = dialogue_option.text
            affinity_delta = dialogue_option.affinity_delta
            frustration_delta = dialogue_option.frustration_delta

        # Salva stato dialogo
        self.active_npc_dialogue = {
            "npc_name": npc_name,
            "dialogue_text": dialogue_text,
            "affinity_delta": affinity_delta,
            "frustration_delta": frustration_delta,
        }

        # Mostra dialogo con opzioni di risposta semplici
        choices = [
            ("Grazie", "positive"),
            ("D'accordo", "neutral"),
            ("Non mi importa", "negative"),
        ]

        self.say(npc_name, [dialogue_text], choices)

    def _handle_npc_response(self, npc_name: str, response) -> None:
        """Gestisce la risposta del player a un dialogo NPC."""
        # Get affinity and frustration deltas from active dialogue
        affinity_delta = 0.0
        frustration_delta = 0.0

        if self.active_npc_dialogue:
            affinity_delta = self.active_npc_dialogue.get("affinity_delta", 0.0)
            frustration_delta = self.active_npc_dialogue.get("frustration_delta", 0.0)

        # Modify deltas based on player response type
        if response == "positive":
            affinity_delta *= 1.2  # Boost positive responses
            frustration_delta *= 0.8
        elif response == "negative":
            affinity_delta *= 0.5  # Reduce positive effect or amplify negative
            frustration_delta *= 1.3
        # neutral is default multiplier (1.0)

        # Aggiorna affinity
        if hasattr(self, "social_system"):
            for edge in self.social_system.state.relationships.values():
                if (edge.person_a_name == self.fede.name and edge.person_b_name == npc_name) or (
                    edge.person_a_name == npc_name and edge.person_b_name == self.fede.name
                ):
                    edge.affinity_score = max(0, min(100, edge.affinity_score + affinity_delta))

                    # Ricalcola convivenza level
                    from systems.social_system import convivenza_from_score

                    edge.convivenza = convivenza_from_score(edge.affinity_score)
                    break

        # Aggiorna frustrazione player
        self.fede.needs.frustrazione = max(
            0, min(100, self.fede.needs.frustrazione + frustration_delta)
        )

        # Mostra risposta semplice
        self.dialogue.close()
        self.say_fede("Grazie per il dialogo", [("Ok", "CLOSE")])

    def _show_relationships_menu(self) -> None:
        """Mostra il menu delle relazioni con affinity e convivenza levels."""
        lines = ["=== RELAZIONI DELLA CASA ===", ""]

        # Per ogni NPC, mostra affinity e convivenza
        if hasattr(self, "npc_system") and hasattr(self, "social_system"):
            npc_states = getattr(self.npc_system, "npc_states", [])
            if not npc_states:
                # Fallback: prova a ottenere NPC dal social system
                npc_states = []
                for relationship_key in self.social_system.state.relationships.keys():
                    names = relationship_key.split(":")
                    for name in names:
                        if name != self.fede.name:
                            # Cerca l'NPC nel roster
                            for npc_char in self.current_level.roommates:
                                if npc_char.name == name:
                                    from dataclasses import dataclass

                                    @dataclass
                                    class NPCStateProxy:
                                        character: object

                                    npc_states.append(NPCStateProxy(character=npc_char))
                                    break

            for npc_state in npc_states:
                npc = npc_state.character

                # Build relationship key (alphabetically sorted)
                person_a = min(self.fede.name, npc.name)
                person_b = max(self.fede.name, npc.name)
                relationship_key = f"{person_a}:{person_b}"

                edge = self.social_system.state.relationships.get(relationship_key)
                if edge:
                    affinity = edge.affinity_score
                    convivenza = edge.convivenza

                    # Crea barra affinity (█ per ogni 10 punti)
                    bars = int(affinity // 10)
                    empty = 10 - bars
                    bar = "█" * bars + "░" * empty

                    # Convivenza level name
                    level_name = convivenza.name.replace("_", " ").title()

                    # Aggiunge la riga
                    lines.append(f"{npc.name}: {level_name}")
                    lines.append(f"  Affinity: [{bar}] {int(affinity)}/100")
                    lines.append("")

        if len(lines) == 2:  # Solo header, nessuna relazione
            lines.append("Nessuna relazione registrata.")
            lines.append("")

        lines.append("Premi 'Chiudi' per tornare al menu")
        self.queue_popup("Relazioni", lines, [Choice("Chiudi", "CLOSE")])

    def _show_stats_menu(self) -> None:
        """Mostra tratti, archetype e statistiche MILANO del personaggio."""
        lines = ["=== STATISTICHE PERSONAGGIO ===", ""]

        archetype = getattr(self.fede, "archetype", "N/D")
        lines.append(f"Archetipo: {archetype}")
        lines.append("")

        traits = getattr(self.fede, "traits", [])
        if traits:
            lines.append("Tratti:")
            for t in traits:
                lines.append(f"- {t}")
        else:
            lines.append("Tratti: nessuno")

        lines.append("")
        milano = getattr(self.fede, "milano", {})
        lines.append("MILANO:")
        lines.append(
            "M:{M}  I:{I}  L:{L}  A:{A}  N:{N}  O:{O}".format(
                M=milano.get("M", 1),
                I=milano.get("I", 1),
                L=milano.get("L", 1),
                A=milano.get("A", 1),
                N=milano.get("N", 1),
                O=milano.get("O", 1),
            )
        )

        lines.append("")
        lines.append("Premi 'Chiudi' per tornare al menu")
        self.queue_popup("Statistiche", lines, [Choice("Chiudi", "CLOSE")])

    # -----------------------------
    # Persistence
    # -----------------------------
    def _load_persistent(self):
        saved = load_save()
        self.rare.flags = dict(saved.get("rare", {}))

        w = saved.get("window", {})
        self.window.dirt = float(w.get("dirt", self.window.dirt))
        self.window.last_clean_day = int(w.get("last_clean_day", self.window.last_clean_day))
        self.window.wind_chain_active = bool(
            w.get("wind_chain_active", self.window.wind_chain_active)
        )
        self.window.wind_chain_step = int(w.get("wind_chain_step", self.window.wind_chain_step))
        self.window.wind_chain_start_game_min = float(
            w.get("wind_chain_start_game_min", self.window.wind_chain_start_game_min)
        )

        we = saved.get("weather", {})
        self.weather.kind = str(we.get("kind", self.weather.kind))
        self.weather.next_change_game_min = float(
            we.get(
                "next_change_game_min",
                self.time.minutes
                + random.uniform(WEATHER_CHANGE_MIN_GAME_MIN, WEATHER_CHANGE_MAX_GAME_MIN),
            )
        )

        fr = saved.get("fridge", {})
        items = []
        for it_dict in fr.get("items", []):
            try:
                fi = FoodItem(
                    name=str(it_dict["name"]),
                    nutrition=float(it_dict["nutrition"]),
                    created_game_min=float(it_dict["created_game_min"]),
                    base_quality=int(it_dict["base_quality"]),
                    source=str(it_dict.get("source", "fridge")),
                    stored_in_fridge=bool(it_dict.get("stored_in_fridge", True)),
                )
                # Restore owner metadata if present in save
                try:
                    owner = str(it_dict.get("owner", ""))
                    if owner:
                        try:
                            fi.owner = owner
                        except Exception as e:
                            logger.debug("Failed to restore owner for fridge item %s: %s", it_dict.get('name'), e, exc_info=True)
                except Exception as e:
                    logger.debug("Error reading owner field for fridge item: %s — %s", it_dict, e, exc_info=True)
                items.append(fi)
            except Exception as e:
                logger.debug("Failed to restore FoodItem from save entry %s: %s", it_dict, e, exc_info=True)
        self.fridge.items = items

        # Load lottery state
        lot = saved.get("lottery", {})
        self.lottery.total_spent = float(lot.get("total_spent", 0.0))
        self.lottery.total_won = float(lot.get("total_won", 0.0))
        self.lottery.last_draw_day = int(lot.get("last_draw_day", -1))
        self.lottery.last_draw_game_minutes = float(lot.get("last_draw_game_minutes", -1440.0))
        self.lottery.last_processed_draw_day = int(lot.get("last_processed_draw_day", -1))

        # Ripristina storico (con retrocompatibilità per vecchi salvataggi)
        for item in lot.get("winning_history", []):
            try:
                day = int(item[0])
                matches = int(item[1])
                winnings = float(item[2])
                # Se il salvataggio vecchio non ha i numeri giocati, usa lista vuota
                player_nums = list(item[3]) if len(item) > 3 else []
                self.lottery.winning_history.append((day, matches, winnings, player_nums))
            except (ValueError, IndexError, TypeError) as e:
                logger.debug("Skipping corrupted lottery history entry %s: %s", item, e, exc_info=True)

        # Ripristina frequenze
        for num_str, count in lot.get("number_frequency", {}).items():
            try:
                self.lottery.number_frequency[int(num_str)] = int(count)
            except (ValueError, TypeError) as e:
                logger.debug("Invalid lottery number_frequency entry %s:%s — %s", num_str, count, e, exc_info=True)

        # Ripristina biglietti NPC e contatori sblocchi
        self.lottery.npc_tickets = []
        for t in lot.get("npc_tickets", []):
            try:
                owner = str(t.get("owner", ""))
                numbers = list(t.get("numbers", []))
                self.lottery.npc_tickets.append({"owner": owner, "numbers": numbers})
            except Exception as e:
                logger.debug("Failed to restore npc_ticket entry %s: %s", t, e, exc_info=True)

        self.lottery.tickets_by_person = {
            str(k): int(v) for k, v in lot.get("tickets_by_person", {}).items()
        }
        self.lottery.scratch_played_by_person = {
            str(k): int(v) for k, v in lot.get("scratch_played_by_person", {}).items()
        }
        self.lottery.dieci_played_by_person = {
            str(k): int(v) for k, v in lot.get("dieci_played_by_person", {}).items()
        }

        # Ripristina stato banca
        b = saved.get("bank", {})
        try:
            self.bank.saldo = float(b.get("saldo", self.bank.saldo))
            self.bank.ultimo_movimento = str(b.get("ultimo_movimento", self.bank.ultimo_movimento))
            self.bank.history = []
            for it in b.get("history", []):
                try:
                    t = str(it[0])
                    amt = float(it[1])
                    reason = str(it[2])
                    self.bank.history.append((t, amt, reason))
                except (ValueError, IndexError, TypeError) as e:
                    logger.debug("Skipping corrupted bank history entry %s: %s", it, e, exc_info=True)
            if len(self.bank.history) > 10:
                self.bank.history = self.bank.history[-10:]
        except Exception as e:
            logger.debug("Failed to load bank state from slot: %s", e, exc_info=True)

        # Ripristina stato notizie
        n = saved.get("news", {})
        try:
            self.news.last_sports_check_day = int(n.get("last_sports_check_day", -1))
            self.news.milan_last_result = str(n.get("milan_last_result", "")) or None
            self.news.articles = []
            for it in n.get("articles", []):
                try:
                    headline = str(it[0])
                    category = str(it[1])
                    timestamp = float(it[2])
                    self.news.articles.append((headline, category, timestamp))
                except Exception as e:
                    logger.debug("Skipping corrupted news article entry %s: %s", it, e, exc_info=True)
            if len(self.news.articles) > 10:
                self.news.articles = self.news.articles[-10:]
        except Exception as e:
            logger.debug("Failed to load news state from slot: %s", e, exc_info=True)

    def _save_persistent(self):
        # Info to show in save slot menu
        day_name = DAYS[self.time.day]
        time_str = fmt_time(self.time.minutes)
        slot_info = f"{day_name} {time_str}"

        payload = {
            "slot_info": slot_info,
            "rare": self.rare.flags,
            "learned_recipes": list(self.learned_recipes),  # Save as list for JSON
            "favorite_team": self.fede.favorite_team,  # Salva squadra del cuore
            "window": {
                "dirt": self.window.dirt,
                "last_clean_day": self.window.last_clean_day,
                "wind_chain_active": self.window.wind_chain_active,
                "wind_chain_step": self.window.wind_chain_step,
                "wind_chain_start_game_min": self.window.wind_chain_start_game_min,
            },
            "weather": {
                "kind": self.weather.kind,
                "next_change_game_min": self.weather.next_change_game_min,
            },
            "fridge": {
                "items": [
                    {
                        "name": it.name,
                        "nutrition": it.nutrition,
                        "created_game_min": it.created_game_min,
                        "base_quality": it.base_quality,
                        "source": it.source,
                        "stored_in_fridge": it.stored_in_fridge,
                        "correct_storage": it.correct_storage,
                        "correct_ingredients": it.correct_ingredients,
                    }
                    for it in self.fridge.items
                ]
            },
            "pantry": {
                "items": [
                    {
                        "name": it.name,
                        "nutrition": it.nutrition,
                        "created_game_min": it.created_game_min,
                        "base_quality": it.base_quality,
                        "source": it.source,
                        "stored_in_fridge": it.stored_in_fridge,
                        "correct_storage": it.correct_storage,
                        "correct_ingredients": it.correct_ingredients,
                    }
                    for it in self.pantry.items
                ]
            },
            "lottery": {
                "total_spent": self.lottery.total_spent,
                "total_won": self.lottery.total_won,
                "last_draw_day": self.lottery.last_draw_day,
                "last_draw_game_minutes": self.lottery.last_draw_game_minutes,
                "winning_history": [(d, m, w, pn) for d, m, w, pn in self.lottery.winning_history],
                "number_frequency": {str(k): v for k, v in self.lottery.number_frequency.items()},
                "npc_tickets": [
                    {"owner": t.get("owner", ""), "numbers": t.get("numbers", [])}
                    for t in self.lottery.npc_tickets
                ],
                "tickets_by_person": self.lottery.tickets_by_person,
                "scratch_played_by_person": self.lottery.scratch_played_by_person,
                "dieci_played_by_person": self.lottery.dieci_played_by_person,
                "last_processed_draw_day": self.lottery.last_processed_draw_day,
            },
            "bank": {
                "saldo": self.bank.saldo,
                "ultimo_movimento": self.bank.ultimo_movimento,
                "history": [(t, a, r) for (t, a, r) in self.bank.history],
            },
            "news": {
                "last_sports_check_day": self.news.last_sports_check_day,
                "milan_last_result": self.news.milan_last_result or "",
                "articles": [(h, c, t) for (h, c, t) in self.news.articles],
            },
        }
        save_state(payload)

    def _load_from_slot_data(self, saved: dict[str, Any]):
        """Load game state from a save slot data dictionary"""
        # Load rare events
        r = saved.get("rare", {})
        self.rare.flags = dict(r)

        # Load learned recipes
        learned_list = saved.get("learned_recipes", [])
        self.learned_recipes = set(learned_list)

        # Load favorite team (if None, keep protagonist default)
        saved_team = saved.get("favorite_team")
        if saved_team is not None:
            self.fede.favorite_team = saved_team

        # Load TV cooking show flag
        self.tv_cooking_show_today_shown = bool(saved.get("tv_cooking_show_today_shown", False))

        # Load window state
        w = saved.get("window", {})
        self.window.dirt = float(w.get("dirt", 0.0))
        self.window.last_clean_day = int(w.get("last_clean_day", -1))
        self.window.wind_chain_active = bool(w.get("wind_chain_active", False))
        self.window.wind_chain_step = int(w.get("wind_chain_step", 0))
        self.window.wind_chain_start_game_min = float(w.get("wind_chain_start_game_min", 0.0))

        # Load weather
        wea = saved.get("weather", {})
        self.weather.kind = str(wea.get("kind", "Soleggiato"))
        self.weather.next_change_game_min = float(wea.get("next_change_game_min", 360.0))

        # Load fridge
        items = []
        for it_dict in saved.get("fridge", {}).get("items", []):
            try:
                it = FoodItem(
                    name=str(it_dict.get("name", "")),
                    nutrition=float(it_dict.get("nutrition", 0.0)),
                    created_game_min=float(it_dict.get("created_game_min", 0.0)),
                    base_quality=int(it_dict.get("base_quality", 1)),
                    source=str(it_dict.get("source", "fridge")),
                    correct_storage=str(it_dict.get("correct_storage", "fridge")),
                    correct_ingredients=bool(it_dict.get("correct_ingredients", False)),
                )
                it.stored_in_fridge = bool(it_dict.get("stored_in_fridge", False))
                items.append(it)
            except Exception as e:
                logger.debug("Failed to restore fridge FoodItem from slot entry %s: %s", it_dict, e, exc_info=True)
        self.fridge.items = items

        # Load pantry
        pantry_items = []
        for it_dict in saved.get("pantry", {}).get("items", []):
            try:
                it = FoodItem(
                    name=str(it_dict.get("name", "")),
                    nutrition=float(it_dict.get("nutrition", 0.0)),
                    created_game_min=float(it_dict.get("created_game_min", 0.0)),
                    base_quality=int(it_dict.get("base_quality", 1)),
                    source=str(it_dict.get("source", "pantry")),
                    correct_storage=str(it_dict.get("correct_storage", "pantry")),
                    correct_ingredients=bool(it_dict.get("correct_ingredients", False)),
                )
                it.stored_in_fridge = bool(it_dict.get("stored_in_fridge", False))
                pantry_items.append(it)
            except Exception as e:
                logger.debug("Failed to restore pantry FoodItem from slot entry %s: %s", it_dict, e, exc_info=True)
        self.pantry.items = pantry_items

        # Load lottery
        lot = saved.get("lottery", {})
        self.lottery.total_spent = float(lot.get("total_spent", 0.0))
        self.lottery.total_won = float(lot.get("total_won", 0.0))
        self.lottery.last_draw_day = int(lot.get("last_draw_day", -1))
        self.lottery.last_draw_game_minutes = float(lot.get("last_draw_game_minutes", -1440.0))

        for item in lot.get("winning_history", []):
            try:
                day = int(item[0])
                matches = int(item[1])
                winnings = float(item[2])
                player_nums = list(item[3]) if len(item) > 3 else []
                self.lottery.winning_history.append((day, matches, winnings, player_nums))
            except Exception as e:
                logger.debug("Skipping corrupted winning_history entry %s: %s", item, e, exc_info=True)

        for num_str, count in lot.get("number_frequency", {}).items():
            try:
                self.lottery.number_frequency[int(num_str)] = int(count)
            except Exception as e:
                logger.debug("Invalid lottery number_frequency entry %s:%s — %s", num_str, count, e, exc_info=True)

        # Load bank
        b = saved.get("bank", {})
        try:
            self.bank.saldo = float(b.get("saldo", 20000.0))
            self.bank.ultimo_movimento = float(b.get("ultimo_movimento", 0.0))
            for item in b.get("history", []):
                try:
                    t = float(item[0])
                    a = float(item[1])
                    r = str(item[2])
                    self.bank.history.append((t, a, r))
                except Exception as e:
                    logger.debug("Skipping corrupted bank history entry %s: %s", item, e, exc_info=True)
            if len(self.bank.history) > 10:
                self.bank.history = self.bank.history[-10:]
        except Exception as e:
            logger.debug("Failed to load bank state from slot: %s", e, exc_info=True)

        # Load news
        try:
            n = saved.get("news", {})
            self.news.last_sports_check_day = int(n.get("last_sports_check_day", -1))
            self.news.milan_last_result = n.get("milan_last_result") or None
            for item in n.get("articles", []):
                try:
                    h = str(item[0])
                    c = str(item[1])
                    t = float(item[2])
                    self.news.articles.append((h, c, t))
                except Exception as e:
                    logger.debug("Skipping corrupted news article entry %s: %s", item, e, exc_info=True)
            if len(self.news.articles) > 10:
                self.news.articles = self.news.articles[-10:]
        except Exception as e:
            logger.debug("Failed to load news state from slot: %s", e, exc_info=True)

    # -------

    # Dialogue helpers
    # -------
    def say(self, title: str, lines: list[str], choices: list[Choice] | None = None) -> None:
        if choices is None:
            choices = [Choice("Chiudi", "CLOSE")]
        self.dialogue.show(title, lines, choices)

    def say_fede(self, raw: str, choices: list[Choice] | None = None) -> None:
        """Federica says something in a dialogue.

        Args:
            raw: Raw text to vocalize.
            choices: Optional dialogue choices for player interaction.
        """
        self.say("Federica", [self.fede.voice(raw)], choices)

    def queue_popup(
        self, title: str, lines: list[str], choices: list[Choice] | None = None
    ) -> None:
        """Queue a popup dialogue to be shown when no dialogue is active.

        Popups are processed sequentially via pump_popups().

        Args:
            title: Dialogue window title.
            lines: List of dialogue lines.
            choices: Optional dialogue choices (defaults to ["Chiudi"]).
        """
        if choices is None:
            choices = [Choice("Chiudi", "CLOSE")]
        self.popup_queue.append((title, list(lines), list(choices)))

    def pump_popups(self) -> None:
        """Process next queued popup if no dialogue is currently open.

        Called each frame to progressively show queued popup messages.
        """
        if self.dialogue.open:
            return
        if self.popup_queue:
            title, lines, choices = self.popup_queue.pop(0)
            self.say(title, lines, choices)

    # -----------------------------
    # Intro
    # -----------------------------
    def _intro(self) -> None:
        """Intro personalizzato basato su livello e protagonista"""
        protagonist = self.current_level.protagonist
        num_roommates = self.current_level.num_roommates
        location = self.current_level.location_name

        intro_lines = [
            self.fede.voice(f"Benvenuto a {location}"),
            self.fede.voice(f"Sono {protagonist.name}, {protagonist.job}"),
        ]

        if num_roommates == 0:
            intro_lines.append(self.fede.voice("Almeno sono solo. Devo solo gestire me stesso"))
        elif num_roommates == 1:
            intro_lines.append(
                self.fede.voice(f"Qui c'è {num_roommates} coinquilino. Spero ci capiamo")
            )
        else:
            intro_lines.append(
                self.fede.voice(
                    f"Qui ci sono {num_roommates} coinquilini. Questa sarà interessante"
                )
            )

        intro_lines.append(self.fede.voice("Adesso devo farla funzionare"))

        self.dialogue.show(
            protagonist.name,
            intro_lines,
            [Choice("Inizia", "CLOSE")],
        )

    # -----------------------------
    # Movement (Federica body)
    # -----------------------------
    def _try_move(self, dx: int, dy: int) -> None:
        if dx == 0 and dy == 0:
            return

        body = self.fede.body
        old = body.copy()

        body.x += dx
        body.y += dy

        body.x = int(clamp(body.x, self.room.x, self.room.right - body.w))
        body.y = int(clamp(body.y, self.room.y, self.room.bottom - body.h))

        # Check collision with NPCs (use same radius as NPC system)
        player_center_x = body.centerx
        player_center_y = body.centery
        for npc in self.npc_system.npc_states:
            dx_npc = player_center_x - npc.x
            dy_npc = player_center_y - npc.y
            dist = (dx_npc * dx_npc + dy_npc * dy_npc) ** 0.5
            if dist < self.npc_system.COLLISION_RADIUS * 2:
                body.topleft = old.topleft
                return

        # Check collision with objects
        for o in self.objects:
            if o["solid"] and body.colliderect(o["rect"]):
                body.topleft = old.topleft
                return

    def _hovered_object(self) -> dict[str, Any] | None:
        # Return the closest interactive object or world item within a threshold
        body = self.fede.body
        px, py = body.center
        candidates: list[tuple[float, dict[str, Any]]] = []

        # World objects
        for o in self.objects:
            rx, ry = o["rect"].center
            dist = math.hypot(px - rx, py - ry)
            if dist <= 120:  # interaction radius
                candidates.append((dist, o))

        # World items (on table etc.)
        for item in self.world_items:
            if item.in_inventory or not item.world_pos:
                continue
            rx, ry = item.world_pos.center
            dist = math.hypot(px - rx, py - ry)
            if dist <= 100:
                candidates.append(
                    (dist, {"id": "world_item", "item": item, "rect": item.world_pos})
                )

        if not candidates:
            return None

        candidates.sort(key=lambda x: x[0])
        return candidates[0][1]

    def _nearby_candidates(self, max_dist: int = 200) -> list[dict[str, Any]]:
        """Return a list of nearby interactive candidates (objects and world items), sorted by distance."""
        body = self.fede.body
        px, py = body.center
        candidates: list[tuple[float, dict[str, Any]]] = []

        for o in self.objects:
            rx, ry = o["rect"].center
            dist = math.hypot(px - rx, py - ry)
            if dist <= max_dist:
                candidates.append((dist, {"type": "object", "id": o["id"], "rect": o["rect"]}))

        for item in self.world_items:
            if item.in_inventory or not item.world_pos:
                continue
            rx, ry = item.world_pos.center
            dist = math.hypot(px - rx, py - ry)
            if dist <= max_dist:
                candidates.append((dist, {"type": "item", "item": item, "rect": item.world_pos}))

        candidates.sort(key=lambda x: x[0])
        return [c for _, c in candidates]

    def open_context_menu(self, candidates: list[dict[str, Any]]):
        """Open a small context dialog listing nearby candidates with action-specific labels."""
        self.dialogue.close()  # Chiudi dialogo precedente

        lines = ["Interazioni vicine:"]
        choices: list[Choice] = []

        action_labels = {
            "tavolo": "Pulisci/Raccogli",
            "frigo": "Apri frigo",
            "dispensa": "Apri dispensa",
            "piano_cottura": "Cucina",
            "letto": "Dormi",
            "divano": "Siediti",
            "finestra": "Guarda fuori",
            "porta": "Vai alla porta",
            "tv": "Accendi TV",
            "gabinetto": "Usa gabinetto",
            "doccia": "Fai la doccia",
        }

        for idx, c in enumerate(candidates):
            if c["type"] == "item":
                itm: Item = c["item"]
                # Usa indice dell'item nel world_items per identificarlo univocamente
                item_idx = self.world_items.index(itm) if itm in self.world_items else -1
                choices.append(Choice(f"📦 Prendi: {itm.name}", "CONTEXT_ITEM_TAKE", item_idx))
            else:
                obj_id = c["id"]
                action = action_labels.get(obj_id, "Interagisci")
                choices.append(Choice(f"{action}", "CONTEXT_INTERACT", obj_id))

        choices.append(Choice("Annulla", "CLOSE"))
        self.say("Interazione", lines, choices)

    # -----------------------------
    # Archetype modifiers
    # -----------------------------
    def _mods(self) -> dict[str, float]:
        arch = self.fede.arch
        mod = {
            "fru_gain": 1.0,
            "food_relief_mult": 1.0,
            "scroll_pos": 0.50,
        }

        if arch.figlio_di_papa:
            mod["food_relief_mult"] *= 1.10

        if arch.superficiale:
            mod["scroll_pos"] += 0.14
            mod["food_relief_mult"] *= 1.15

        if arch.intollerante:
            mod["fru_gain"] *= 1.18
            mod["scroll_pos"] -= 0.14

        mod["scroll_pos"] = clamp(mod["scroll_pos"], 0.05, 0.95)
        return mod

    # -----------------------------
    # Phone
    # -----------------------------
    def open_phone(self):
        """Delega al menu_handler"""
        self.menu_handler.open_phone()

    def open_phone_order_menu(self):
        """Delega al menu_handler"""
        self.menu_handler.open_phone_order_menu()

    def open_phone_altro_menu(self):
        """Delega al menu_handler"""
        self.menu_handler.open_phone_altro_menu()

    def open_phone_spesa_menu(self):
        """Delega al menu_handler"""
        self.menu_handler.open_phone_spesa_menu()

    def show_recipes_menu(self):
        """Delega al menu_handler"""
        self.menu_handler.show_recipes_menu()

    def show_recipe_ingredients(self, recipe_name: str):
        """Delega al menu_handler"""
        self.menu_handler.show_recipe_ingredients(recipe_name)

    def select_recipe_ingredients(self, recipe_name: str):
        """Delega al menu_handler"""
        self.menu_handler.select_recipe_ingredients(recipe_name)

    def open_inventory_menu(self):
        """Delega al menu_handler"""
        self.menu_handler.open_inventory_menu()

    def open_borsa_saves(self):
        """Delega al menu_handler"""
        self.menu_handler.open_borsa_saves()

    def open_phone_inventory(self):
        """Delega al menu_handler"""
        self.menu_handler.open_phone_inventory()

    def open_phone_bank(self):
        """Delega al menu_handler"""
        self.menu_handler.open_phone_bank()

    def generate_news(self) -> tuple[str, float]:
        """Delega al news_handler"""
        return self.news_handler.generate_news()

    def generate_sports_news(self) -> tuple[str, float]:
        """Delega al news_handler"""
        return self.news_handler.generate_sports_news()

    def open_phone_news(self):
        """Delega al news_handler"""
        self.news_handler.open_phone_news()

    def inspect_item(self, idx: int):
        """Delega al menu_handler"""
        self.menu_handler.inspect_item(idx)

    def open_lottery_stats(self):
        """Delega al menu_handler"""
        self.menu_handler.open_lottery_stats()

    def open_phone_saves(self):
        """Delega al menu_handler"""
        self.menu_handler.open_phone_saves()

    def show_affari_tuoi_channel(self) -> None:
        """Delega al menu_handler"""
        self.menu_handler.show_affari_tuoi_channel()

    def show_news_menu(self):
        """Delega al menu_handler"""
        self.menu_handler.show_news_menu()

    def show_news_viewer(self, news_type: str = "general"):
        """Delega al menu_handler"""
        self.menu_handler.show_news_viewer(news_type)

    # -----------------------------
    # -----------------------------
    # Delivery
    # -----------------------------
    def update_weather(self) -> None:
        """Update weather conditions by delegating to weather system.

        Handles weather changes, transitions between states (sunny/cloudy/rain/etc.).
        """
        self.weather_system.update_weather()

    def update_window_dirt(self, dt_game_minutes: float) -> None:
        """Update window dirt accumulation by delegating to house system.

        Args:
            dt_game_minutes: Time elapsed in game minutes.
        """
        self.house_system.update_window_dirt(dt_game_minutes)

    # -----------------------------
    # Animation update
    # -----------------------------
    def _update_animation(self, dt: float) -> None:
        """Update character animation state.

        Handles idle bobbing animation when not in dialogue.

        Args:
            dt: Delta time in real seconds.
        """
        fede = self.fede
        fede.animation_timer += dt

        # Determina automaticamente lo stato basato su cosa sta facendo
        if self.dialogue.open:
            # Se sta parlando o in dialogo, no movimento
            if fede.animation_state == "idle":
                self._animate_idle(dt)
        else:
            # Altrimenti idle con bobbing
            self._animate_idle(dt)

    def _animate_idle(self, dt: float) -> None:
        """Idle animation with gentle vertical bobbing.

        Creates smooth sinusoidal movement at 0.5 Hz with 3px amplitude.

        Args:
            dt: Delta time in real seconds.
        """
        fede = self.fede

        # NOTE: Bobbing animation uses sinusoidal movement for smooth visual effect
        # Frequency and amplitude configurable via UI constants (CHAR_BOB_*)
        bobbing_freq = CHAR_BOB_FREQUENCY  # Hz (from UI constants)
        amplitude = CHAR_BOB_AMPLITUDE  # pixels (from UI constants)
        fede.animation_timer = fede.animation_timer % (1.0 / bobbing_freq)

        # Sinusoide per movimento fluido
        progress = fede.animation_timer * bobbing_freq * 2 * math.pi
        fede.bob_offset = amplitude * math.sin(progress)

    def _update_dialogue_fade(self, dt: float) -> None:
        """Update dialogue fade in/out animation.

        Handles smooth alpha transitions for menu animations.

        Args:
            dt: Delta time in real seconds.
        """
        FADE_SPEED = 1.05  # Alpha units per second (adjust for faster/slower fade)

        if self.dialogue.open:
            # Fade in: increase alpha towards 255
            if self.dialogue.alpha < 255:
                self.dialogue.alpha = min(255, int(self.dialogue.alpha + FADE_SPEED * 255 * dt))
        else:
            # Fade out: decrease alpha towards 0 (already closed via close())
            pass  # Alpha is set to 0 in dialogue.close()

    def _update_tooltip(self, dt: float) -> None:
        """Update tooltip state: detect hovered objects and manage fade animation.

        Args:
            dt: Delta time in real seconds.
        """
        TOOLTIP_FADE_SPEED = 1.5  # Faster fade for tooltip

        # Get mouse position
        mouse_pos = pygame.mouse.get_pos()

        # Find hovered object
        hovered = None
        for obj in self.objects:
            if obj["rect"].collidepoint(mouse_pos) and not self.dialogue.open:
                hovered = obj["id"]
                break

        # Update hovered object
        if hovered != self.tooltip_object_id:
            self.tooltip_object_id = hovered
            self.tooltip_alpha = 0  # Reset alpha when changing objects

        # Update tooltip alpha
        if self.tooltip_object_id and OBJECT_TOOLTIPS.get(self.tooltip_object_id):
            # Fade in
            if self.tooltip_alpha < 220:
                self.tooltip_alpha = min(
                    220, int(self.tooltip_alpha + TOOLTIP_FADE_SPEED * 220 * dt)
                )
        else:
            # Fade out
            if self.tooltip_alpha > 0:
                self.tooltip_alpha = max(0, int(self.tooltip_alpha - TOOLTIP_FADE_SPEED * 220 * dt))

    # -----------------------------
    # House update (passive frustration + escalation)
    # -----------------------------
    def update_house(self, dt: float) -> None:
        """Update house state: passive frustration, dirt escalation.

        Handles table dirt state (clean → dirty → crust) and frustration decay.

        Args:
            dt: Delta time in real seconds.
        """
        self.house_system.update_house(dt)

    def update_cooking(self, dt: float) -> None:
        """Update cooking state: timers, food decay, quality changes.

        Args:
            dt: Delta time in real seconds.
        """
        self.cooking_system.update(self, dt)

    def update_affari_tuoi(self, dt: float) -> None:
        """Update Affari Tuoi TV show state.

        Args:
            dt: Delta time in real seconds.
        """
        self.affari_tuoi_system.update(self, dt)

    def update_lottery(self) -> None:
        """Update lottery state and check for draws.

        Checks if it's draw time (Mon/Wed/Fri at 20:00), generates winning
        numbers, compares with player ticket if purchased.
        """
        if self.lottery_handler:
            self.lottery_handler.update_lottery()

    def _process_lottery_draws_between(
        self,
        start_day: int,
        start_minutes: float,
        end_day: int,
        end_minutes: float,
    ) -> None:
        """Processa eventuali estrazioni avvenute durante un salto temporale.

        Utile per il sonno: se l'orario di estrazione cade dentro l'intervallo,
        forza l'estrazione e aggiorna storico/vincite.
        """
        week_minutes = 7 * 1440
        start_total = (start_day * 1440) + start_minutes
        end_total = (end_day * 1440) + end_minutes

        if end_total < start_total:
            end_total += week_minutes

        draw_times: list[float] = []
        draw_minute = LOTTERY_DRAW_HOUR * 60
        for day in LOTTERY_DRAW_DAYS:
            draw_total = (day * 1440) + draw_minute
            for offset in (0, week_minutes):
                draw_total_adj = draw_total + offset
                if start_total < draw_total_adj <= end_total:
                    draw_times.append(draw_total_adj)

        if not draw_times:
            return

        original_day = self.time.day
        original_minutes = self.time.minutes

        for draw_total in sorted(draw_times):
            draw_day = int((draw_total // 1440) % 7)
            draw_minutes = float(draw_total % 1440)
            self.time.day = draw_day
            self.time.minutes = draw_minutes
            self.update_lottery()

        self.time.day = original_day
        self.time.minutes = original_minutes

    # -----------------------------
    # Food system delegates
    def _food_relief(self, eff_quality: int, temp: str) -> float:
        """Delega al cooking system"""
        return self.cooking_system.food_relief(eff_quality, temp)

    def _count_ingredient(self, ingredient_name: str) -> int:
        """Delega al cooking system"""
        return self.cooking_system.count_ingredient(ingredient_name)

    def _count_ingredient_in_inventory(self, ingredient_name: str) -> int:
        """Delega al cooking system"""
        return self.cooking_system.count_ingredient_in_inventory(ingredient_name)

    def _can_cook_with_inventory(self, recipe_name: str) -> bool:
        """Delega al cooking system"""
        return self.cooking_system.can_cook_with_inventory(recipe_name)

    def _get_missing_ingredients(self, recipe_name: str) -> list[str]:
        """Delega al cooking system"""
        return self.cooking_system.get_missing_ingredients(recipe_name)

    def _check_recipe_ingredients(self, recipe_name: str) -> bool:
        """Delega al cooking system"""
        return self.cooking_system.check_recipe_ingredients(recipe_name)

    def _can_cook_recipe(self, recipe_name: str) -> bool:
        """Delega al cooking system"""
        return self.cooking_system.can_cook_recipe(recipe_name)

    def _consume_ingredients(self, recipe_name: str) -> bool:
        """Delega al cooking system"""
        return self.cooking_system.consume_ingredients(recipe_name)

    def _cook_recipe(self, recipe_name: str) -> None:
        """Delega al cooking system"""
        return self.cooking_system.cook_recipe(recipe_name)

    def _eat_food_item(self, item: FoodItem) -> None:
        """Delega al cooking system"""
        return self.cooking_system.eat_food_item(item)

    def _count_ingredient_in_storage(self, ingredient_name: str) -> int:
        """Delega al cooking system"""
        return self.cooking_system.count_ingredient_in_storage(ingredient_name)

    def _cook_pan_item(self, ingredient_name: str) -> None:
        """Delega al cooking system"""
        return self.cooking_system.cook_pan_item(ingredient_name)

    def _cook_on_stove(self, recipe_name: str) -> None:
        """Delega al cooking system"""
        return self.cooking_system.cook_on_stove(recipe_name)

    def _recipe_ingredients_selector(self, recipe_name: str) -> None:
        """Delega al cooking system"""
        return self.cooking_system.recipe_ingredients_selector(recipe_name)

    def _cook_with_selected_ingredients(
        self,
        recipe_name: str,
        selected_ingredients: list[tuple[str, int]],
        correct: bool,
    ) -> None:
        """Delega al cooking system"""
        return self.cooking_system.cook_with_selected_ingredients(
            recipe_name, selected_ingredients, correct
        )

    def _check_and_discover_recipes_from_ingredients(
        self, ingredients_used: list[tuple[str, int]]
    ) -> None:
        """Delega al cooking system"""
        return self.cooking_system.check_and_discover_recipes_from_ingredients(ingredients_used)

    def _organize_spesa_minigame(self) -> None:
        """Delega al cooking system"""
        return self.cooking_system.organize_spesa_minigame()

    # -----------------------------
    # Window / door (systems)
    # -----------------------------
    def _window_observe_lines(self) -> list[str]:
        night = is_night(self.time.minutes)
        kind = self.weather.kind

        if kind in ("wind", "storm", "hail"):
            if not self.window.wind_chain_active and random.random() < 0.45:
                self.window.wind_chain_active = True
                self.window.wind_chain_step = 0
                self.window.wind_chain_start_game_min = self.time.minutes
                return [self.fede.voice("Il vento continua fortissimo e onestamente ho paura")]

            if self.window.wind_chain_active:
                step = self.window.wind_chain_step
                self.window.wind_chain_step += 1

                if step == 0:
                    return [self.fede.voice("Non mi sento in sicurezza")]
                if step == 1:
                    return [
                        self.fede.voice(
                            "Lo sento attraverso le tapparelle e i vetri della finestra"
                        )
                    ]

                if (self.time.minutes - self.window.wind_chain_start_game_min) >= 120:
                    if step == 2:
                        return [
                            self.fede.voice(
                                "Aggiornamento: il vento fa un rumore come una AMG biturbo, lo scarico"
                            )
                        ]
                    if step == 3:
                        self.window.wind_chain_active = False
                        return [
                            self.fede.voice(
                                "Fa un rumore invasivo, fuori dal comune per essere un vento normale"
                            )
                        ]

                return [self.fede.voice("Non passa")]

        if not night:
            return [
                self.fede.voice(
                    random.choice(
                        [
                            "Urcaaa, oggi Dio s’è dato da fare!",
                            "Ottima giornata per andare al parco.",
                            "Il sole bacia i belli, ma secca le merde.",
                            "Andrei volentieri all’idroscafo.",
                            "Quella signora dice di avere le tette parlanti!",
                        ]
                    )
                )
            ]

        if kind == "clear":
            return [
                self.fede.voice(
                    random.choice(
                        [
                            "Particolari misteriosi così… nel blu più blu.",
                            "Non ci sono stelle a Milano…",
                            "Ma dove va quello?",
                            "Se potessi uscire…",
                        ]
                    )
                )
            ]

        return [
            self.fede.voice(
                random.choice(
                    [
                        "’ttana bagassa che tuono!",
                        "Volevo uscire ma… temo non sia il caso.",
                        "Meglio andare a dormire.",
                        "Ma… è grandine?",
                    ]
                )
            )
        ]

    def _door_observe_lines(self) -> list[str]:
        night = is_night(self.time.minutes)
        if night:
            return [
                self.fede.voice(
                    random.choice(
                        [
                            "Uscire adesso? No.",
                            "Domani.",
                            "Notte fonda e io qui.",
                            "Meglio restare.",
                        ]
                    )
                )
            ]
        return [
            self.fede.voice(
                random.choice(
                    [
                        "Potrei uscire.",
                        "Ma per fare cosa.",
                        "Fuori c’è gente.",
                        "Dentro almeno so cosa aspettarmi.",
                        "Milano non scappa.",
                    ]
                )
            )
        ]

    def _pickup_delivery_to_eat_or_store(self):
        if not (self.delivery.active and self.delivery.arrived and (not self.delivery.lost)):
            self.say_fede("Non c'è nessuno")
            return

        # Se è una spesa, apri il mini-game di organizzazione
        if self.delivery.spesa_items:
            self._organize_spesa_minigame()
            return

        if str(self.delivery.food) in ALTRO_MENU:
            item_name = str(self.delivery.food)
            lines = [
                self.fede.voice(f"Il rider mi lascia un pacco: {item_name.lower()}"),
                self.fede.voice("Lo apro adesso o lo lascio lì?"),
            ]
            choices = [
                Choice("Apri pacco", "DELIVERY_OPEN_PACCO", item_name),
                Choice("Non ora", "CLOSE"),
            ]
            self.say("Porta", lines, choices)
            return

        def attempt_steal_from_person_spesa(self, owner_name: str, item_index: int) -> bool:
            """Attempt to steal an item from a person's stored groceries (`person_spesa`).

            Removes the item from `person_spesa[owner_name]` and adds it to the player's fridge.
            Discovery chance applies and causes social penalty + frustrazione for the owner.
            """
            try:
                ps = getattr(self, "person_spesa", {})
                owner_list = ps.get(owner_name, [])
                if not owner_list or item_index < 0 or item_index >= len(owner_list):
                    self.say_fede("Non c'è nulla da prendere.")
                    return False

                item_name, qty = owner_list.pop(item_index)

                from models.food import FoodItem

                fi = FoodItem(
                    name=item_name,
                    nutrition=0.5,
                    created_game_min=self.time.minutes if hasattr(self, "time") else 0,
                    base_quality=1,
                    source="stolen",
                    stored_in_fridge=True,
                )
                try:
                    self.fridge.add_item(fi)
                except Exception as e:
                    logger.exception(
                        "Fridge.add_item failed when stealing from person spesa for %s: %s",
                        item_name,
                        e,
                        exc_info=True,
                    )
                    from models.character import Item as WorldItem

                    it = WorldItem(item_name, "food", "", True, None)
                    self.fede.inventory.append(it)

                if hasattr(self, "queue_popup"):
                    self.queue_popup(
                        "Federica",
                        [self.fede.voice(f"Ho preso {item_name} dalla spesa di {owner_name}.")],
                    )

                import random

                discovered = random.random() < 0.35
                if discovered:
                    # social penalty
                    try:
                        person_a = min(self.fede.name, owner_name)
                        person_b = max(self.fede.name, owner_name)
                        key = f"{person_a}:{person_b}"
                        if (
                            hasattr(self, "social_system")
                            and key in self.social_system.state.relationships
                        ):
                            edge = self.social_system.state.relationships[key]
                            edge.affinity_score = max(0.0, edge.affinity_score - 20.0)
                    except Exception as e:
                        logger.exception(
                            "Failed applying social penalty during steal discovery for %s: %s",
                            owner_name,
                            e,
                            exc_info=True,
                        )

                    try:
                        npc_sys = getattr(self, "npc_system", None)
                        if npc_sys:
                            npc_state = next(
                                (n for n in npc_sys.npc_states if n.character.name == owner_name),
                                None,
                            )
                            if npc_state:
                                npc_state.needs.add_frustrazione(1.5)
                    except Exception as e:
                        logger.exception(
                            "Failed to apply frustrazione to NPC %s during steal discovery: %s",
                            owner_name,
                            e,
                            exc_info=True,
                        )

                    if hasattr(self, "queue_popup"):
                        self.queue_popup(
                            owner_name,
                            [f"{owner_name}, qualcuno ha preso qualcosa dalla tua spesa!"],
                        )

                return True
            except Exception as e:
                logger.exception("attempt_steal_from_person_spesa failed for %s: %s", owner_name, e, exc_info=True)
                return False

    def attempt_steal_from_pending(self, owner_name: str) -> bool:
        """Tentativo del giocatore di rubare un oggetto da una consegna non ancora ritirata.

        Regole semplici:
        - Cerca una pending delivery per `owner_name` che sia `arrived` e non `picked_up`.
        - Se presente, rimuove il primo item dal pacco e lo aggiunge al frigo del giocatore.
        - C'è una probabilità di essere scoperti: se scoperti, si applica una penalità di relazione e
          si aggiunge frustrazione all'NPC proprietario.
        """
        try:
            pending = getattr(self, "pending_deliveries", [])
            d = next(
                (
                    x
                    for x in pending
                    if x.owner == owner_name
                    and x.arrived
                    and not x.picked_up
                    and getattr(x, "spesa_items", None)
                ),
                None,
            )
            if not d:
                self.say_fede("Non c'è nulla da rubare lì.")
                return False

            # Pop one item from the spesa package
            try:
                item_name, qty = d.spesa_items.pop(0)
            except Exception as e:
                logger.exception(
                    "Failed popping spesa item from pending delivery %s: %s",
                    getattr(d, "spesa_items", None),
                    e,
                    exc_info=True,
                )
                self.say_fede("Non trovo niente da prendere.")
                return False

            # Create a FoodItem and add to player's fridge
            fi = FoodItem(
                name=item_name,
                nutrition=0.5,
                created_game_min=self.time.minutes if hasattr(self, "time") else 0,
                base_quality=1,
                source="stolen",
                stored_in_fridge=True,
            )
            # Mark original owner on the stolen item so UI can display ownership
            try:
                fi.owner = owner_name
            except Exception as e:
                logger.exception("Failed to assign owner %s to stolen FoodItem: %s", owner_name, e, exc_info=True)
            try:
                self.fridge.add_item(fi)
            except Exception as e:
                # fallback: append to fede.inventory as Item
                logger.exception("Fridge.add_item failed for stolen item %s: %s", item_name, e, exc_info=True)
                from models.character import Item as WorldItem

                it = WorldItem(item_name, "food", "", True, None)
                self.fede.inventory.append(it)

            if hasattr(self, "queue_popup"):
                self.queue_popup(
                    "Federica",
                    [self.fede.voice(f"Ho preso {item_name} dal pacco di {owner_name}.")],
                )

            # Discovery chance -> social penalty
            import random

            discovered = random.random() < 0.35
            if discovered:
                # Reduce affinity between fede and owner
                try:
                    person_a = min(self.fede.name, owner_name)
                    person_b = max(self.fede.name, owner_name)
                    key = f"{person_a}:{person_b}"
                    if (
                        hasattr(self, "social_system")
                        and key in self.social_system.state.relationships
                    ):
                        edge = self.social_system.state.relationships[key]
                        edge.affinity_score = max(0.0, edge.affinity_score - 20.0)
                except Exception as e:
                    logger.exception("Failed applying social penalty for %s during npc steal: %s", owner_name, e, exc_info=True)

                # Increase owner's frustrazione if NPC present
                try:
                    npc_sys = getattr(self, "npc_system", None)
                    if npc_sys:
                        npc_state = next(
                            (n for n in npc_sys.npc_states if n.character.name == owner_name), None
                        )
                        if npc_state:
                            npc_state.needs.add_frustrazione(1.5)
                except Exception as e:
                    logger.exception("Failed to add frustrazione to NPC %s during npc steal: %s", owner_name, e, exc_info=True)

                if hasattr(self, "queue_popup"):
                    self.queue_popup(
                        owner_name, [f"{owner_name}, qualcuno ha preso qualcosa dalla tua spesa!"]
                    )

            return True
        except Exception as e:
            logger.exception("attempt_steal_from_pending failed for %s: %s", owner_name, e, exc_info=True)
            return False

    def npc_attempt_steal(self, npc_name: str) -> bool:
        """NPC attempts to steal an item from other roommates' pending deliveries or stored spesa.

        If successful, the item is moved into `person_spesa[npc_name]`. If discovered, social penalties applied.
        """
        try:
            # Find a target owner (not npc_name) with available pending arrived deliveries first
            pending = getattr(self, "pending_deliveries", [])
            target = None
            for d in pending:
                if (
                    d.owner
                    and d.owner != npc_name
                    and getattr(d, "arrived", False)
                    and not getattr(d, "picked_up", False)
                ):
                    target = ("pending", d)
                    break

            if not target:
                # Try stored person_spesa
                ps = getattr(self, "person_spesa", {})
                for owner, items in ps.items():
                    if owner != npc_name and items:
                        target = ("stored", owner)
                        break

            if not target:
                return False

            import random

            if target[0] == "pending":
                d = target[1]
                try:
                    item_name, qty = d.spesa_items.pop(0)
                except Exception as e:
                    logger.exception("Failed to pop item from pending for npc %s: %s", npc_name, e, exc_info=True)
                    return False
                # Put into npc's person_spesa
                self.person_spesa.setdefault(npc_name, []).append((item_name, qty))
                # Possible discovery
                discovered = random.random() < 0.25
                if discovered:
                    # Owner gets frustrated
                    try:
                        npc_sys = getattr(self, "npc_system", None)
                        if npc_sys:
                            owner_state = next(
                                (n for n in npc_sys.npc_states if n.character.name == d.owner), None
                            )
                            if owner_state:
                                owner_state.needs.add_frustrazione(1.5)
                    except Exception as e:
                        logger.exception("Failed to add frustrazione to owner %s after npc steal: %s", getattr(d, 'owner', None), e, exc_info=True)
                return True

            if target[0] == "stored":
                owner = target[1]
                items = self.person_spesa.get(owner, [])
                if not items:
                    return False
                item = items.pop(0)
                self.person_spesa.setdefault(npc_name, []).append(item)
                discovered = random.random() < 0.20
                if discovered:
                    try:
                        person_a = min(npc_name, owner)
                        person_b = max(npc_name, owner)
                        key = f"{person_a}:{person_b}"
                        if (
                            hasattr(self, "social_system")
                            and key in self.social_system.state.relationships
                        ):
                            edge = self.social_system.state.relationships[key]
                            edge.affinity_score = max(0.0, edge.affinity_score - 18.0)
                    except Exception as e:
                        logger.exception("Failed applying social penalty for stored steal %s->%s: %s", npc_name, owner, e, exc_info=True)
                    try:
                        owner_state = None
                        npc_sys = getattr(self, "npc_system", None)
                        if npc_sys:
                            owner_state = next(
                                (n for n in npc_sys.npc_states if n.character.name == owner), None
                            )
                            if owner_state:
                                owner_state.needs.add_frustrazione(1.2)
                    except Exception as e:
                        logger.exception("Failed to add frustrazione to owner %s after stored steal: %s", owner, e, exc_info=True)
                return True

            return False
        except Exception as e:
            logger.exception("npc_attempt_steal top-level failure for %s: %s", npc_name, e, exc_info=True)
            return False

        # Altrimenti, è un delivery normale
        correct_storage = FOOD_STORAGE_LOCATIONS.get(str(self.delivery.food), "fridge")

        item = FoodItem(
            name=str(self.delivery.food),
            nutrition=float(self.delivery.nutrition),
            created_game_min=self.time.minutes,
            base_quality=int(self.delivery.quality),
            source="delivery",
            stored_in_fridge=False,
            correct_storage=correct_storage,
        )

        lines = [
            self.fede.voice(f"Il rider aspetta con {item.name.lower()}"),
            self.fede.voice("Decido adesso: mangio o rimando?"),
        ]

        choices = [
            Choice("Mangia ora", "DELIVERY_EAT_NOW", item),
            Choice("Metti in frigo", "DELIVERY_STORE_FRIDGE", item),
            Choice("Non ora", "CLOSE"),
        ]
        self.say("Porta", lines, choices)

    def _apply_altro_delivery_effect(self, item_name: str) -> None:
        """Applica l'effetto temporaneo degli ordini "Altro"."""
        effect_data = ALTRO_EFFECTS.get(item_name)
        if not effect_data:
            self.say_fede("Non capisco cosa sia nel pacco")
            return

        duration_minutes = float(effect_data["duration_days"]) * 1440.0
        effect = TimedEffect(
            effect_id=item_name,
            remaining_minutes=duration_minutes,
            hunger_drift_per_min=float(effect_data["hunger_drift_per_min"]),
            sleep_drift_per_min=float(effect_data["sleep_drift_per_min"]),
            frustrazione_drift_per_min=float(effect_data["frustrazione_drift_per_min"]),
            expire_frustrazione=float(effect_data["expire_frustrazione"]),
            label=str(effect_data.get("label", item_name)),
        )
        self.add_timed_effect(effect)
        self.say_fede(f"Apro il pacco: {item_name.lower()}")

    def _recipe_ingredients_selector(self, recipe_name: str):
        """Mini-game: scegli gli ingredienti per una ricetta non imparata"""
        if recipe_name not in RECIPES:
            self.say_fede("Ricetta non trovata")
            return

        # Carica lo stato del mini-game se esiste
        if not hasattr(self, "_recipe_selector_state"):
            ingredients, _, _ = RECIPES[recipe_name]
            self._recipe_selector_state = {
                "recipe_name": recipe_name,
                "required_ingredients": list(ingredients),  # [(name, qty), ...]
                "selected_ingredients": [],  # [(name, qty), ...]
                "current_idx": 0,
            }

        state = self._recipe_selector_state

        # Se siamo arrivati al fine della selezione
        if state["current_idx"] >= len(state["required_ingredients"]):
            # Verifica se gli ingredienti selezionati sono corretti
            selected_names = {ing[0] for ing in state["selected_ingredients"]}
            required_names = {ing[0] for ing in state["required_ingredients"]}
            correct = selected_names == required_names

            # Cucina con gli ingredienti selezionati
            self._cook_with_selected_ingredients(
                recipe_name, state["selected_ingredients"], correct
            )
            del self._recipe_selector_state
            return

        # Seleziona l'ingrediente corrente
        ing_name, qty_needed = state["required_ingredients"][state["current_idx"]]
        available = self._count_ingredient(ing_name)

        lines = [
            self.fede.voice(f"Seleziono {ing_name} per {recipe_name}"),
            f"Ne ho: {available} | Ne serve: {qty_needed}",
        ]

        choices = []
        if available >= qty_needed:
            choices.append(
                Choice(
                    f"Uso questo ({available})",
                    "RECIPE_SELECT_ING",
                    (recipe_name, ing_name, qty_needed),
                )
            )
        else:
            lines.append(self.fede.voice(f"Manca {qty_needed - available}..."))
            choices.append(Choice("Non ho abbastanza", "CLOSE"))

        choices.append(Choice("Annulla ricetta", "CLOSE"))

        self.say("Scegli ingredienti", lines, choices)

    def _cook_with_selected_ingredients(
        self,
        recipe_name: str,
        selected_ingredients: list[tuple[str, int]],
        correct: bool,
    ):
        """Cucina una ricetta con ingredienti selezionati manualmente"""
        ingredients, _, cook_time = RECIPES[recipe_name]
        nutrition = calculate_recipe_nutrition(recipe_name)

        # Consuma ingredienti
        if not self._consume_ingredients(recipe_name):
            self.say_fede("Errore nel consumare gli ingredienti")
            return

        # Passa il tempo di cottura
        self.time.minutes += cook_time
        self.fede.add_frustrazione(-0.05)

        # Crea il piatto cotto con il flag correct_ingredients basato sulla selezione
        cooked_item = FoodItem(
            name=recipe_name,
            nutrition=nutrition,
            created_game_min=self.time.minutes,
            base_quality=1,
            source="cooked",
            stored_in_fridge=True,
            correct_storage="fridge",
            correct_ingredients=correct,  # True se ingredienti corretti, False se sbagliati
        )

        self.fridge.items.insert(0, cooked_item)

        if correct:
            self.say_fede(f"Ho cucinato {recipe_name}. Credo che sia venuto bene!")
        else:
            self.say_fede(f"Ho cucinato {recipe_name}. Speriamo vada bene...")

        self.dialogue.close()

        # Verifica se scopre nuove ricette mischiando ingredienti
        self._check_and_discover_recipes_from_ingredients(selected_ingredients)

    def _check_and_discover_recipes_from_ingredients(self, ingredients_used: list[tuple[str, int]]):
        """Scopri ricette casualmente mischiando ingredienti"""
        # DISABLED - no auto-discovery from mixing ingredients
        # Recipes must be learned from TV cooking show or other explicit sources
        pass

    def _organize_spesa_minigame(self):
        """Mini-game: decidi dove mettere ogni ingrediente della spesa"""
        # Se è la prima volta che apriamo questo menu, il rider se ne va subito
        if self.delivery.spesa_current_index == 0:
            self.queue_popup("Porta", [self.fede.voice("Il rider se ne va.")])
            self.delivery.picked_up = True
            self.delivery.active = False

        if self.delivery.spesa_current_index >= len(self.delivery.spesa_items):
            # Finito! Chiudi dialog
            self.say_fede("Perfetto! Ho organizzato tutto.")
            return

        item_name, qty = self.delivery.spesa_items[self.delivery.spesa_current_index]
        correct_storage = FOOD_STORAGE_LOCATIONS.get(item_name, "fridge")

        lines = [
            self.fede.voice(f"Dove metto {item_name}?"),
        ]

        # Mostra suggerimento solo se ha sbagliato almeno 2 volte
        wrong_count = self.delivery.spesa_wrong_placements.get(item_name, 0)
        if wrong_count >= 2:
            if correct_storage == "fridge":
                lines.append(self.fede.voice("(Questo dovrebbe stare al freddo...)"))
            else:
                lines.append(self.fede.voice("(Questo preferisce un luogo fresco e asciutto...)"))

        choices = [
            Choice("In frigo", "SPESA_STORE_ITEM", (item_name, qty, "fridge")),
            Choice("In dispensa", "SPESA_STORE_ITEM", (item_name, qty, "pantry")),
            Choice("Non ora", "CLOSE"),
        ]
        self.say("Organizza spesa", lines, choices)

    # -----------------------------
    # Interactions (objects)
    # -----------------------------
    def interact(self, obj_id: str):
        if obj_id == "finestra":
            lines = self._window_observe_lines()

            if self.window.dirt > 0.80 and random.random() < 0.35:
                lines.append(
                    self.fede.voice(
                        "La finestra è sporca. Mi fa venire voglia di non guardare più fuori"
                    )
                )

            choices: list[Choice] = []
            if self.window.dirt >= 0.75:
                choices.append(Choice("Pulisci la finestra", "WINDOW_CLEAN"))
            choices.append(Choice("Chiudi", "CLOSE"))

            if (
                is_night(self.time.minutes)
                and self.weather.kind in ("wind", "storm", "hail")
                and not self.rare.seen("rare_window_badnight_first")
            ):
                self.rare.mark("rare_window_badnight_first")
                lines.append(
                    self.fede.voice(
                        "È una di quelle notti che ti cambiano l'umore senza chiedere permesso"
                    )
                )

            self.say("Finestra", lines, choices)
            return

        if obj_id == "borsa":
            self.open_inventory_menu()
            return

        if obj_id == "porta":
            if (
                self.delivery.active
                and self.delivery.arrived
                and (not self.delivery.picked_up)
                and (not self.delivery.lost)
            ):
                self._pickup_delivery_to_eat_or_store()
                return

            choices = [Choice("Esci", "EXIT_DOOR"), Choice("Chiudi", "CLOSE")]

            # Se ha cibo bruciato in inventario, mostra opzione per buttarlo
            burnt_food = None
            burnt_idx = -1
            for idx, item in enumerate(self.fede.inventory):
                if isinstance(item, FoodItem) and "bruciato" in item.name.lower():
                    burnt_food = item
                    burnt_idx = idx
                    break

            if burnt_food:
                choices.insert(0, Choice("Butta cibo bruciato", "THROW_BURNT_FOOD", burnt_idx))

            self.say(
                "Porta",
                self._door_observe_lines()
                + [self.fede.voice("La maniglia è fredda. Fuori c'è il quartiere. Non ancora")],
                choices,
            )
            return

        if obj_id == "divano":
            self.say(
                "Divano",
                [self.fede.voice("Mi siedo. Ma il tempo non è gratis")],
                [
                    Choice("Riposa 15 min", "DIVANO_REST", 15),
                    Choice("Riposa 60 min", "DIVANO_REST", 60),
                    Choice("Guarda TV (scrolla)", "DIVANO_TV"),
                    Choice("Ascolta musica", "DIVANO_MUSIC"),
                    Choice("Alzati", "CLOSE"),
                ],
            )
            return

        if obj_id == "frigo":
            self.fridge.seed_if_empty(self.time.minutes)

            choices: list[Choice] = []
            choices.append(Choice("Mangia", "FRIDGE_MENU_EAT"))
            choices.append(Choice("Cucina", "FRIDGE_MENU_COOK"))
            if self.fede.inventory:
                choices.append(Choice("Posiziona ingrediente", "FRIDGE_MENU_STORE"))
            choices.append(Choice("Chiudi", "CLOSE"))

            self.say("Frigo", ["Apri il frigo.", "Cosa vuoi fare?"], choices)
            return

        if obj_id == "dispensa":
            self.pantry.seed_if_empty(self.time.minutes)

            choices: list[Choice] = []
            if not self.pantry.items:
                choices.append(Choice("È vuota", "CLOSE"))
            else:
                for idx, it in enumerate(self.pantry.items):
                    q = it.effective_quality(self.time.minutes)
                    qlab = ["bassa", "media", "alta"][q]
                    # Permetti di mangiare gli alimenti della dispensa
                    label = f"{it.name} ({qlab})"
                    choices.append(Choice(label, "PANTRY_EAT", idx))
            choices.append(Choice("Chiudi", "CLOSE"))

            self.say("Dispensa", ["Luogo fresco e asciutto.", "Scegli."], choices)
            return

        if obj_id == "piano_cottura":
            """Piano cottura: prendi piatto cotto o inizia cottura"""
            choices: list[Choice] = []

            # Se c'è un piatto in cottura e è pronto (>10 min)
            if self.cooking.is_cooking and self.cooking.cooking_item:
                elapsed = self.time.minutes - self.cooking.start_time_game_min
                # Determina il tempo necessario in base al tipo
                if self.cooking.recipe_name:
                    required_time = 30.0
                else:
                    required_time = 10.0

                if elapsed >= required_time and elapsed < (required_time + 10.0):
                    choices.append(Choice("Prendi piatto cotto", "TAKE_COOKED_PLATE"))
                elif elapsed >= (required_time + 10.0):
                    self.say_fede("Il piatto è bruciato! Devo pulire.")
                    return
                else:
                    # Ancora in cottura - opzione per interrompere prematuramente
                    remaining = int(required_time - elapsed)
                    choices.append(
                        Choice(
                            f"Interrompi cottura (mancano {remaining} min - cibo crudo!)",
                            "INTERRUPT_COOKING",
                        )
                    )

            # Opzioni normali - se non c'è piatto in cottura o è ancora in corso
            if not self.cooking.is_cooking:
                # Mostro menu cottura: Spadella o Ricetta
                choices.append(Choice("Cucina", "FRIDGE_MENU_COOK"))

            # Opzione per pulire il piano cottura
            if self.cooking.dirt_points > 0:
                choices.append(Choice("Pulisci il piano cottura", "CLEAN_COOKING_PAN"))

            choices.append(Choice("Chiudi", "CLOSE"))

            self.say(
                "Piano Cottura",
                [self.fede.voice("Qui cucino. Se ho gli ingredienti...")],
                choices,
            )
            return

        if obj_id == "gabinetto":
            b = self.fede.needs.bathroom_level()
            urgency_msg = ""
            if b > 0.92:
                urgency_msg = "(Urge molto)"
            elif b > 0.72:
                urgency_msg = "(Abbastanza)"
            else:
                urgency_msg = ""

            self.say(
                "Gabinetto",
                [self.fede.voice(f"Mi serve. {urgency_msg}".strip())],
                [
                    Choice("Pipì", "GABINETTO_PIPI"),
                    Choice("Cacca", "GABINETTO_CACCA"),
                    Choice("Scrolla social", "GABINETTO_SCROLL"),
                    Choice("Rimanda", "CLOSE"),
                ],
            )
            return

        if obj_id == "doccia":
            hy = self.fede.needs.hygiene_level()
            urgency_msg = ""
            if hy > 0.75:
                urgency_msg = "(Sono uno schifo)"
            else:
                urgency_msg = "(Va bene, ma...)"

            self.say(
                "Doccia",
                [self.fede.voice(f"Una doccia. {urgency_msg}")],
                [
                    Choice("Doccia veloce (5 min)", "DOCCIA_USE", 5),
                    Choice("Doccia lunga (15 min)", "DOCCIA_USE", 15),
                    Choice("Dopo", "CLOSE"),
                ],
            )
            return

        if obj_id == "piano_cottura":
            """Piano cottura: cucina con ingredienti nell'inventario"""
            if not self.fede.inventory:
                self.say_fede("Non ho niente da cucinare")
                return

            # Mostra cosa hai in inventario
            inv_list = ", ".join(it.name for it in self.fede.inventory)

            choices = []

            # Trova ricette che puoi fare con quello che hai
            available_recipes = []
            for recipe_name in RECIPES.keys():
                if recipe_name in self.learned_recipes:  # Solo ricette conosciute
                    if self._can_cook_with_inventory(recipe_name):
                        available_recipes.append(recipe_name)

            if self.learned_recipes:
                for recipe_name in sorted(self.learned_recipes):
                    ingredients, _, cook_time = RECIPES[recipe_name]
                    # Abbrevia gli ingredienti
                    ing_str = ", ".join(
                        f"{INGREDIENT_ABBR.get(ing[0], ing[0])} x{ing[1]}" for ing in ingredients
                    )

                    if recipe_name in available_recipes:
                        # Ricetta fattibile
                        choices.append(
                            Choice(
                                f"✓ Cucina {recipe_name} ({cook_time} min) [{ing_str}]",
                                "STOVE_COOK",
                                recipe_name,
                            )
                        )
                    else:
                        # Ricetta non fattibile - mostra cosa manca
                        missing = self._get_missing_ingredients(recipe_name)
                        missing_str = ", ".join(missing)
                        choices.append(
                            Choice(
                                f"✗ {recipe_name} - Mancano: {missing_str}",
                                "SHOW_MISSING_INGREDIENTS",
                                recipe_name,
                            )
                        )
            else:
                choices.append(Choice("Non posso cucinare niente", "CLOSE"))

            choices.append(Choice("Chiudi", "CLOSE"))
            self.say("Piano cottura", [f"Inventario: {inv_list}", ""], choices)
            return

        if obj_id == "tavolo":
            st = self.house.table_state()

            # Controlla se ci sono oggetti sul tavolo
            items_on_table = [item for item in self.world_items if not item.in_inventory]

            choices = []
            lines = []

            if st == "CLEAN":
                lines.append(self.fede.voice("Il tavolo è pulito. Raro"))
            else:
                msg = "Il tavolo è sporco" if st == "DIRTY" else "Il tavolo è incrostato"
                lines.append(self.fede.voice(msg))

            # Aggiungi opzione per raccogliere oggetti
            if items_on_table:
                lines.append("")
                for item in items_on_table:
                    item_idx = self.world_items.index(item) if item in self.world_items else -1
                    if item_idx >= 0:
                        owner_label = ""
                        try:
                            owner = getattr(it, "owner", None)
                            if owner and owner != getattr(self.fede, "name", ""):
                                owner_label = f" — di {it.owner}"
                        except Exception as e:
                            logger.exception(
                                "Failed reading owner for fridge item %s: %s",
                                getattr(it, 'name', None),
                                e,
                                exc_info=True,
                            )
                            owner_label = ""
                            owner_label = ""
                        choices.append(
                            Choice(
                                f"Prendi: {item.name}{owner_label}", "CONTEXT_ITEM_TAKE", item_idx
                            )
                        )

            choices.append(Choice("Pulisci il tavolo", "CLEAN_TABLE"))
            choices.append(Choice("Lascia stare", "CLOSE"))

            self.say("Tavolo", lines, choices)
            return

        if obj_id == "letto":
            self.say(
                "Letto",
                [self.fede.voice("Se dormo, il mondo decide al posto mio")],
                [
                    Choice("Dormi 1 ora", "SLEEP", 1),
                    Choice("Dormi 4 ore", "SLEEP", 4),
                    Choice("Dormi 8 ore", "SLEEP", 8),
                    Choice("Dormi 12 ore", "SLEEP", 12),
                    Choice("Alzati", "CLOSE"),
                ],
            )
            return

        if obj_id == "lavandino":
            hy = self.fede.needs.hygiene_level()

            self.say(
                "Lavandino",
                [self.fede.voice("Mi lavo. Che faccio?")],
                [
                    Choice("Lava la faccia", "LAVANDINO_FACCIA"),
                    Choice("Lava le mani", "LAVANDINO_MANI"),
                    Choice("Lava i denti", "LAVANDINO_DENTI"),
                    Choice("Specchiati", "LAVANDINO_SPECCHIO"),
                    Choice("Chiudi", "CLOSE"),
                ],
            )
            return

        if obj_id == "tv":
            choices = [
                Choice("Canale 1", "TV_CHANNEL", 1),
                Choice("Canale 2", "TV_CHANNEL", 2),
                Choice("Canale 3", "TV_CHANNEL", 3),
            ]

            # Add Affari Tuoi if show is on air (20:30-21:20)
            if self.affari_tuoi_system.is_show_on_air():
                choices.append(Choice("Affari Tuoi", "TV_AFFARI_TUOI"))

            # Mostra Canale Lotto solo se c'è stata un'estrazione nelle ultime 24 ore di gioco
            if (
                self.lottery.winning_numbers
                and (self.time.minutes - self.lottery.last_draw_game_minutes) < 1440
            ):
                choices.append(Choice("Canale Lotto", "TV_LOTTO"))

            choices.append(Choice("Spegni", "CLOSE"))

            self.say(
                "TV",
                [self.fede.voice("Accendo la TV. Forse trovo qualcosa di interessante.")],
                choices,
            )
            return

    def handle_object_interaction(self, obj_id: str):
        """Alias per il metodo interact. Utilizzato per richiamare le interazioni con gli oggetti."""
        self.interact(obj_id)

    # -----------------------------
    # Events
    # -----------------------------
    def _ctx(self) -> EventContext:
        return EventContext(
            fede=self.fede,
            time=self.time,
            house=self.house,
            delivery=self.delivery,
            real_elapsed=self.real_elapsed,
        )

    def _build_events(self) -> list[GameEvent]:
        def rumori_lines(ctx: EventContext) -> list[str]:
            return [
                ctx.fede.voice(
                    random.choice(
                        [
                            "Un rumore lontano. Poi niente",
                            "Passi. Non qui",
                            "L'acqua scorre e si interrompe di colpo",
                            "Una porta sbatte piano",
                        ]
                    )
                )
            ]

        def rumori_choices(ctx: EventContext) -> list[Choice]:
            can_check = ctx.fede.milano["I"] >= 1
            return [
                Choice("Ignora", "CLOSE"),
                Choice(
                    "Controlla la casa",
                    "RUMORI_CHECK",
                    disabled=not can_check,
                    reason="Serve più Intuito",
                ),
            ]

        def blackout_lines(ctx: EventContext) -> list[str]:
            return [ctx.fede.voice("La luce muore. E la casa diventa un'altra cosa")]

        def blackout_choices(ctx: EventContext) -> list[Choice]:
            return [
                Choice("Aspetta", "CLOSE"),
                Choice("Cerca una candela", "BLACKOUT_SEARCH"),
            ]

        def blackout_apply(min_s: float, max_s: float, fru: float):
            def _a(ctx: EventContext):
                self.blackout_timer = random.uniform(min_s, max_s)
                ctx.fede.add_frustrazione(fru)

            return _a

        def piatti_lines(ctx: EventContext) -> list[str]:
            st = ctx.house.table_state()
            if st == "CRUST":
                return [
                    ctx.fede.voice("Il tavolo è incrostato. È ufficiale: la casa mi sta vincendo")
                ]
            if st == "DIRTY":
                return [ctx.fede.voice("Il tavolo è sporco. E nessuno si muove")]
            return [ctx.fede.voice("La casa è troppo silenziosa. È così che inizia lo sporco")]

        def piatti_choices(ctx: EventContext) -> list[Choice]:
            can_social = ctx.fede.milano["L"] >= 1
            can_res = ctx.fede.milano["N"] >= 1
            return [
                Choice(
                    "Pulisci il tavolo",
                    "CLEAN_TABLE",
                    disabled=(ctx.house.table_state() == "CLEAN"),
                    reason="È già pulito",
                ),
                Choice(
                    "Scrivi sul gruppo casa",
                    "DISHES_CHAT",
                    disabled=not can_social,
                    reason="Serve più Socialità",
                ),
                Choice(
                    "Fingi di non vedere",
                    "DISHES_IGNORE",
                    disabled=not can_res,
                    reason="Serve più Resistenza",
                ),
            ]

        def pacco_lines(ctx: EventContext) -> list[str]:
            return [
                ctx.fede.voice(
                    "Un pacco senza mittente. Milano fa così: ti mette in mano scelte finte"
                )
            ]

        def pacco_choices(ctx: EventContext) -> list[Choice]:
            can_i = ctx.fede.milano["I"] >= 1
            return [
                Choice("Lo apri", "PACCO_OPEN"),
                Choice("Lo lasci lì", "CLOSE"),
                Choice(
                    "Controlli l'etichetta",
                    "PACCO_CHECK",
                    disabled=not can_i,
                    reason="Serve più Intuito",
                ),
            ]

        def festa_lines(ctx: EventContext) -> list[str]:
            return [ctx.fede.voice("Un vicino ha deciso che la notte è sua. E anche la tua")]

        def festa_choices(ctx: EventContext) -> list[Choice]:
            can_social = ctx.fede.milano["L"] >= 1
            return [
                Choice("Tappi e basta", "FESTA_ENDURE"),
                Choice(
                    "Bussi",
                    "FESTA_KNOCK",
                    disabled=not can_social,
                    reason="Serve più Socialità",
                ),
                Choice("Segnali all'amministratore", "FESTA_ADMIN"),
            ]

        return [
            GameEvent(
                "EVT_AMB_RUMORI",
                "MEDIA",
                "AMBIENTALE",
                0.6,
                2.0,
                "Federica",
                rumori_lines,
                rumori_choices,
            ),
            GameEvent(
                "EVT_AMB_BLACKOUT",
                "LIEVE",
                "AMBIENTALE",
                0.35,
                0.7,
                "Federica",
                blackout_lines,
                blackout_choices,
                blackout_apply(25, 60, 0.05),
            ),
            GameEvent(
                "EVT_AMB_BLACKOUT",
                "MEDIA",
                "AMBIENTALE",
                0.18,
                0.45,
                "Federica",
                blackout_lines,
                blackout_choices,
                blackout_apply(60, 120, 0.10),
            ),
            GameEvent(
                "EVT_AMB_PACCO",
                "MEDIA",
                "AMBIENTALE",
                1.1,
                0.5,
                "Federica",
                pacco_lines,
                pacco_choices,
            ),
            GameEvent(
                "EVT_CONV_FESTA_VICINO",
                "MEDIA",
                "CONVIVENZA",
                0.08,
                1.0,
                "Federica",
                festa_lines,
                festa_choices,
            ),
            GameEvent(
                "EVT_CONV_PIATTI",
                "MEDIA",
                "CONVIVENZA",
                0.45,
                0.40,
                "Federica",
                piatti_lines,
                piatti_choices,
            ),
            GameEvent(
                "EVT_CONV_PIATTI",
                "CRITICA",
                "CONVIVENZA",
                0.18,
                0.28,
                "Federica",
                piatti_lines,
                piatti_choices,
            ),
        ]

    def _event_weight(self, ev: GameEvent, ctx: EventContext) -> float:
        base = ev.weight_night if is_night(ctx.time.minutes) else ev.weight_day
        if ev.id_base == "EVT_CONV_PIATTI":
            st = ctx.house.table_state()
            if st == "CRUST":
                return base + 1.1
            if st == "DIRTY":
                return base + 0.6
        return base

    def _fire_event(self):
        ctx = self._ctx()
        candidates: list[tuple[float, GameEvent]] = []
        for ev in self.events:
            w = self._event_weight(ev, ctx)
            if w > 0:
                candidates.append((w, ev))

        chosen = weighted_choice(candidates)
        if not chosen:
            return

        chosen.on_open(ctx)
        self.say(chosen.title, chosen.lines(ctx), chosen.choices(ctx))
        self.event_cooldown = EVENT_COOLDOWN_REAL_SECONDS

    def _should_fire_forced_event(self) -> bool:
        now = self.time.minutes
        last = self.time.last_forced_event_at_game_min
        return (now - last) >= FORCED_EVENT_EVERY_GAME_MINUTES

    def _mark_forced_event_fired(self):
        self.time.last_forced_event_at_game_min = self.time.minutes

    @staticmethod
    def _tv_schedule(channel_id: int) -> list[dict[str, object]]:
        if channel_id == 1:
            return [
                {"start": 0, "end": 60, "title": "Speciale TG", "kind": "news"},
                {"start": 61, "end": 180, "title": "Film in bianco e nero", "kind": "regular"},
                {"start": 181, "end": 300, "title": "Replica", "kind": "regular"},
                {"start": 301, "end": 420, "title": "Notizie", "kind": "news"},
                {"start": 421, "end": 540, "title": "Cartoni", "kind": "regular"},
                {"start": 541, "end": 704, "title": "Mattino Italia", "kind": "regular"},
                {"start": 705, "end": 780, "title": "Cazzo me magno", "kind": "cooking"},
                {"start": 781, "end": 840, "title": "Notizie", "kind": "news"},
                {
                    "start": 841,
                    "end": 900,
                    "title": "Due cuori due bistecche",
                    "kind": "regular",
                },
                {"start": 901, "end": 1120, "title": "Pomeriggio con voi", "kind": "regular"},
                {
                    "start": 1121,
                    "end": 1200,
                    "title": "Uno snauzer per amico",
                    "kind": "regular",
                },
                {"start": 1201, "end": 1260, "title": "Notizie", "kind": "news"},
                {"start": 1261, "end": 1380, "title": "Storie d'Italia", "kind": "regular"},
                {"start": 1381, "end": 1439, "title": "Tribuna politica", "kind": "regular"},
            ]

        if channel_id == 2:
            return [
                {"start": 0, "end": 360, "title": "Rerun Notturni", "kind": "regular"},
                {"start": 360, "end": 420, "title": "Buongiorno Ridendo", "kind": "regular"},
                {"start": 420, "end": 480, "title": "Cartoni per Tutti", "kind": "regular"},
                {
                    "start": 480,
                    "end": 540,
                    "title": "Notizie Umoristiche",
                    "kind": "news",
                },
                {
                    "start": 540,
                    "end": 660,
                    "title": "Film: La Vita è Bella",
                    "kind": "regular",
                },
                {"start": 660, "end": 720, "title": "Cucina Comica", "kind": "cooking"},
                {"start": 720, "end": 780, "title": "Quiz Famigliare", "kind": "regular"},
                {
                    "start": 780,
                    "end": 840,
                    "title": "Documentario: Vita in Città",
                    "kind": "regular",
                },
                {
                    "start": 840,
                    "end": 960,
                    "title": "Serie: Amici di Quartiere",
                    "kind": "regular",
                },
                {"start": 960, "end": 1020, "title": "Sport Buffi", "kind": "regular"},
                {
                    "start": 1020,
                    "end": 1080,
                    "title": "Talk Show: Confessioni Ridicole",
                    "kind": "regular",
                },
                {
                    "start": 1080,
                    "end": 1200,
                    "title": "Film: Vacanze Disastrose",
                    "kind": "regular",
                },
                {"start": 1200, "end": 1260, "title": "Notizie Serale", "kind": "news"},
                {
                    "start": 1260,
                    "end": 1380,
                    "title": "Serie: Famiglia Caotica",
                    "kind": "regular",
                },
                {"start": 1380, "end": 1440, "title": "Notte di Sketch", "kind": "regular"},
            ]

        return [
            {"start": 0, "end": 360, "title": "Rerun Notturni", "kind": "regular"},
            {"start": 360, "end": 420, "title": "Mattina Attiva", "kind": "regular"},
            {"start": 420, "end": 480, "title": "Cartoni Educativi", "kind": "regular"},
            {"start": 480, "end": 540, "title": "Notizie del Mattino", "kind": "news"},
            {
                "start": 540,
                "end": 660,
                "title": "Film: Avventure Quotidiane",
                "kind": "regular",
            },
            {"start": 660, "end": 720, "title": "Cucina Sana", "kind": "cooking"},
            {"start": 720, "end": 780, "title": "Quiz Culturale", "kind": "regular"},
            {
                "start": 780,
                "end": 840,
                "title": "Documentario: Natura Urbana",
                "kind": "regular",
            },
            {"start": 840, "end": 960, "title": "Serie: Vita Moderna", "kind": "regular"},
            {"start": 960, "end": 1020, "title": "Sport in Diretta", "kind": "regular"},
            {
                "start": 1020,
                "end": 1080,
                "title": "Talk Show: Storie Vere",
                "kind": "regular",
            },
            {"start": 1080, "end": 1200, "title": "Film: Famiglia Unita", "kind": "regular"},
            {"start": 1200, "end": 1260, "title": "Notizie Serale", "kind": "news"},
            {
                "start": 1260,
                "end": 1380,
                "title": "Serie: Misteri Quotidiani",
                "kind": "regular",
            },
            {
                "start": 1380,
                "end": 1440,
                "title": "Notte Rilassante",
                "kind": "regular",
            },
        ]

    def _tv_get_program(self, channel_id: int, minutes: float) -> dict[str, object]:
        schedule = self._tv_schedule(channel_id)
        current_min = int(minutes) % 1440
        for program in schedule:
            if program["start"] <= current_min < program["end"]:
                return program
        return schedule[-1]

    def _tv_advance_time(self, minutes: float) -> None:
        self.time.minutes += minutes
        while self.time.minutes >= 1440:
            self.time.minutes -= 1440
            self.time.day = (self.time.day + 1) % 7
            self.fede.needs.meals_today = 0.0
            self.fede.needs.sleep_today_hours = 0.0
            self.time.last_forced_event_at_game_min = self.time.minutes
            self.tv_cooking_show_today_shown = False
            self._auto_ludopatici_superenalotto()

    def _tv_show_channel(self, channel_id: int) -> None:
        schedule = self._tv_schedule(channel_id)
        current_min = int(self.time.minutes) % 1440

        lines = [
            f"Canale {channel_id}",
            f"Ora: {fmt_time(self.time.minutes)}",
            "",
            "PALINSESTO:",
        ]

        current_program = self._tv_get_program(channel_id, self.time.minutes)
        max_items = 8
        offset_key = f"tv_schedule_offset_{channel_id}"
        offset = int(getattr(self, offset_key, 0))
        max_offset = max(0, len(schedule) - max_items)
        offset = max(0, min(max_offset, offset))
        setattr(self, offset_key, offset)

        visible = schedule[offset : offset + max_items]
        for program in visible:
            start = int(program["start"])
            end = int(program["end"])
            title = str(program["title"])
            is_current = start <= current_min < end
            prefix = "▶ " if is_current else "  "
            lines.append(f"{prefix}{fmt_time(start)}-{fmt_time(end)} {title}")

        watch_enabled = int(current_program["start"]) <= current_min < int(current_program["end"])

        choices = [
            Choice(
                "Guarda il programma in onda",
                "TV_PROGRAM_WATCH",
                {"channel": channel_id},
                disabled=not watch_enabled,
                reason="Non è in onda",
            ),
        ]
        if offset > 0:
            choices.append(Choice("↑ Scorri", "TV_SCHED_UP", channel_id))
        if offset < max_offset:
            choices.append(Choice("↓ Scorri", "TV_SCHED_DOWN", channel_id))
        choices.append(Choice("Indietro", "TV_MENU"))

        self.say("TV", lines, choices)

    def _tv_show_news_slot(self, slot_minutes: int) -> None:
        if self.news_system is None:
            self.queue_popup("TV", ["Sistema notizie non disponibile."])
            return

        self.news_system.generate_daily_news(self.time.day)
        current_news = self.news_system.get_news_for_time_slot(slot_minutes)
        current_news = [n for n in current_news if n.news_type == "general"]

        if not current_news:
            self.queue_popup("TV", [self.fede.voice("Non c'è niente di nuovo al TG.")])
            return

        unread_news = [n for n in current_news if not n.seen]
        news_to_show = unread_news[0] if unread_news else current_news[0]
        self.news_system.mark_news_as_seen(news_to_show.id)

        mood_effect = self.news_system.get_mood_effect(news_to_show)
        self.fede.add_frustrazione(mood_effect)

        category_labels = {
            "very_positive": "OTTIMA NOTIZIA",
            "positive": "Buona notizia",
            "neutral": "Notizia",
            "negative": "Cattiva notizia",
            "very_negative": "PESSIMA NOTIZIA",
        }
        label = category_labels.get(news_to_show.category, "Notizia")

        lines = [f"📰 {label}\n", news_to_show.text]
        if abs(mood_effect) > 0.01:
            if mood_effect < 0:
                lines.append(f"\n(Ti senti {'molto ' if abs(mood_effect) > 0.03 else ''}meglio)")
            else:
                lines.append(f"\n(Ti senti {'molto ' if abs(mood_effect) > 0.03 else ''}peggio)")

        self.queue_popup("TV", lines)

    def _check_tv_cooking_show(self):
        """Controlla se è il momento di mostrare il programma di cucina (11:45-13:00)"""
        now = self.time.minutes
        # 11:45 = 705 minuti, 13:00 = 780 minuti
        if 705 <= now <= 780:  # 11:45-13:00
            # Nessun popup automatico - il player vede "Cazzo me magno?" nel menu TV
            pass
        else:
            # Reset il flag quando esce dalla fascia oraria
            if now > 780:  # Dopo le 13:00
                self.tv_cooking_show_today_shown = False

    def _auto_ludopatici_superenalotto(self) -> None:
        """Livello 4: i ludopatici giocano 5 schedine Superenalotto al giorno."""
        if not hasattr(self, "current_level"):
            return
        if self.current_level.level_num != 4:
            return
        if self.ludopatici_last_day == self.time.day:
            return

        self.ludopatici_last_day = self.time.day

        if not self.lottery_handler:
            return

        for npc_state in self.npc_system.npc_states:
            npc = npc_state.character
            if npc.name == self.fede.name:
                continue
            self.lottery_handler.buy_quick_ticket(npc.name, count=5)

    def _build_save_payload(self) -> dict[str, Any]:
        """Costruisce il payload per il salvataggio (evita duplicazione)"""
        return {
            "slot_info": f"{DAYS[self.time.day]} {fmt_time(self.time.minutes)}",
            "rare": self.rare.flags,
            "learned_recipes": list(self.learned_recipes),
            "tv_cooking_show_today_shown": self.tv_cooking_show_today_shown,
            "window": {
                "dirt": self.window.dirt,
                "last_clean_day": self.window.last_clean_day,
                "wind_chain_active": self.window.wind_chain_active,
                "wind_chain_step": self.window.wind_chain_step,
                "wind_chain_start_game_min": self.window.wind_chain_start_game_min,
            },
            "weather": {
                "kind": self.weather.kind,
                "next_change_game_min": self.weather.next_change_game_min,
            },
            "fridge": {
                "items": [
                    {
                        "name": it.name,
                        "nutrition": it.nutrition,
                        "created_game_min": it.created_game_min,
                        "base_quality": it.base_quality,
                        "source": it.source,
                        "stored_in_fridge": it.stored_in_fridge,
                        "correct_storage": it.correct_storage,
                        "correct_ingredients": it.correct_ingredients,
                    }
                    for it in self.fridge.items
                ]
            },
            "pantry": {
                "items": [
                    {
                        "name": it.name,
                        "nutrition": it.nutrition,
                        "created_game_min": it.created_game_min,
                        "base_quality": it.base_quality,
                        "source": it.source,
                        "stored_in_fridge": it.stored_in_fridge,
                        "correct_storage": it.correct_storage,
                        "correct_ingredients": it.correct_ingredients,
                    }
                    for it in self.pantry.items
                ]
            },
            "lottery": {
                "total_spent": self.lottery.total_spent,
                "total_won": self.lottery.total_won,
                "last_draw_day": self.lottery.last_draw_day,
                "last_draw_game_minutes": self.lottery.last_draw_game_minutes,
                "winning_history": [(d, m, w, pn) for d, m, w, pn in self.lottery.winning_history],
                "number_frequency": {str(k): v for k, v in self.lottery.number_frequency.items()},
            },
            "bank": {
                "saldo": self.bank.saldo,
                "ultimo_movimento": self.bank.ultimo_movimento,
                "history": [(t, a, r) for (t, a, r) in self.bank.history],
            },
            "news": {
                "last_sports_check_day": self.news.last_sports_check_day,
                "milan_last_result": self.news.milan_last_result or "",
                "articles": [(h, c, t) for (h, c, t) in self.news.articles],
            },
        }

    # -----------------------------
    # Actions
    # -----------------------------
    def _resolve_action(self, action: str, data: Any):
        # === UI / CLOSE ===
        if action == "CLOSE":
            self.audio_manager.play("menu_close")
            self.dialogue.close()
            if hasattr(self, "active_npc_dialogue"):
                self.active_npc_dialogue = None
            return

        # Risposte a dialoghi NPC
        if action.startswith("NPC_RESPONSE_"):
            from systems.npc_dialogue import PlayerResponse

            if (
                hasattr(self, "active_npc_dialogue")
                and self.active_npc_dialogue
                and isinstance(data, PlayerResponse)
            ):
                self._handle_npc_response(self.active_npc_dialogue["npc_name"], data)
                self.active_npc_dialogue = None
            return

        # === PHONE / MENUS ===
        if action == "PHONE_ORDER_MENU":
            self.open_phone_order_menu()
            return

        if action == "PHONE_SPESA_MENU":
            self.open_phone_spesa_menu()
            return

        if action == "PHONE_VIEW_OTHER_SPESA":
            self.menu_handler.open_phone_view_other_spesa()
            return

        if action == "STEAL_FROM_PERSON_SPESA":
            # data = (owner, index)
            try:
                owner, idx = data
                self.attempt_steal_from_person_spesa(owner, int(idx))
            except Exception as e:
                logger.exception("STEAL_FROM_PERSON_SPESA action failed for data %s: %s", data, e, exc_info=True)
            return

        if action == "VIEW_PENDING":
            # data = owner_name -> allow attempt to steal from pending arrived
            try:
                owner = str(data)
                # Use existing attempt_steal_from_pending
                self.attempt_steal_from_pending(owner)
            except Exception as e:
                logger.exception("VIEW_PENDING action failed for data %s: %s", data, e, exc_info=True)
            return

        if action == "PHONE_ALTRO_MENU":
            self.open_phone_altro_menu()
            return

        if action == "SPESA_ADD":
            # data è il nome del prodotto
            item_name = data
            if item_name not in self.spesa_cart:
                self.spesa_cart[item_name] = 0
            self.spesa_cart[item_name] += 1
            self.spesa_last_sel = self.dialogue.sel  # Salva la selezione corrente
            self.open_phone_spesa_menu()
            return

        if action == "SPESA_CHECKOUT":
            # Ordina tutto il carrello
            self.delivery_system.start_spesa_delivery()
            return

        if action == "SPESA_CLEAR":
            self.spesa_cart.clear()
            self.spesa_last_sel = 0  # Reset selezione quando svuoti il carrello
            self.open_phone_spesa_menu()
            return

        if action == "PHONE_BACK":
            self.open_phone()
            return

        if action == "BORSA_SAVES":
            self.open_borsa_saves()
            return

        if action == "BORSA_BACK":
            self.open_inventory_menu()
            return

        if action == "PHONE_ORDER":
            self.dialogue.close()
            self.delivery_system.start_delivery(str(data))
            return

        if action == "PHONE_LOTTERY_MENU":
            self.lottery_handler.open_phone_lottery_menu()
            return
        if action == "PHONE_BANK":
            self.open_phone_bank()
            return

        if action == "PHONE_NEWS":
            self.open_phone_news()
            return

        # === LOTTERY ===
        if action == "LOTTERY_PLAY":
            self.lottery_handler.lottery_rules()
            return

        if action == "LOTTERY_START_SELECTION":
            self.lottery_handler.lottery_start_selection()
            return

        if action == "LOTTERY_RANDOM_FULL":
            self.lottery_handler.lottery_generate_random()
            return

        if action == "LOTTERY_MENU":
            self.lottery_handler.lottery_menu()
            return

        if action == "LOTTERY_BUY":
            self.lottery_handler.lottery_buy()
            return

        if action == "LOTTERY_STATS":
            self.lottery_handler.open_lottery_stats()
            return

        if action == "LOTTERY_SCRATCH_MENU":
            self.lottery_handler.scratch_menu()
            return

        if action == "LOTTERY_SCRATCH_BUY":
            self.lottery_handler.scratch_buy(str(data))
            return

        if action == "LOTTERY_DIECI_MENU":
            self.lottery_handler.dieci_menu()
            return

        if action == "LOTTERY_DIECI_START_SELECTION":
            self.lottery_handler.dieci_start_selection(int(data))
            return

        if action == "LOTTERY_DIECI_PLAY":
            stake = int(data) if data is not None else None
            self.lottery_handler.dieci_play(stake)
            return

        if action == "ITEM_TAKE":
            item: Item = data
            self._take_item(item)
            return

        if action == "ITEM_INSPECT":
            idx = int(data)
            self.inspect_item(idx)
            return

        if action == "CONTEXT_INTERACT":
            # Data is object id
            self.dialogue.close()
            self.interact(str(data))
            return

        if action == "CONTEXT_ITEM_TAKE":
            # Data is item index in world_items
            self.dialogue.close()
            idx = int(data)
            if 0 <= idx < len(self.world_items):
                self._take_item(self.world_items[idx])
            return

        if action == "TV_NEWS":
            self.dialogue.close()
            self.show_news_menu()  # Mostra menu principale
            return

        if action == "NEWS_MENU":
            self.show_news_menu()  # Torna al menu
            return

        if action == "NEWS_SPORTS":
            self.show_news_viewer("sports")  # Mostra notizie sportive
            return

        if action == "NEWS_GENERAL":
            self.show_news_viewer("general")  # Mostra notizie generali
            return

        if action == "NEWS_NEXT":
            # Deprecato, ora usa NEWS_SPORTS o NEWS_GENERAL
            self.show_news_menu()
            return

        if action == "TV_LOTTO":
            self.lottery_handler.show_tv_lotto_channel()
            return

        if action == "TV_AFFARI_TUOI":
            self.show_affari_tuoi_channel()
            return

        if action == "TV_MENU":
            self.dialogue.close()
            self.interact("tv")
            return

        if action == "TV_CHANNEL":
            self._tv_show_channel(int(data))
            return

        if action == "TV_SCHED_UP":
            channel_id = int(data)
            offset_key = f"tv_schedule_offset_{channel_id}"
            offset = int(getattr(self, offset_key, 0))
            setattr(self, offset_key, max(0, offset - 1))
            self._tv_show_channel(channel_id)
            return

        if action == "TV_SCHED_DOWN":
            channel_id = int(data)
            offset_key = f"tv_schedule_offset_{channel_id}"
            offset = int(getattr(self, offset_key, 0))
            schedule = self._tv_schedule(channel_id)
            max_offset = max(0, len(schedule) - 8)
            setattr(self, offset_key, min(max_offset, offset + 1))
            self._tv_show_channel(channel_id)
            return

        if action == "TV_PROGRAM_WATCH":
            payload = data or {}
            channel_id = int(payload.get("channel", 1))
            program = self._tv_get_program(channel_id, self.time.minutes)
            start = int(program["start"])
            end = int(program["end"])
            kind = str(program["kind"])
            title = str(program["title"])

            self.dialogue.close()
            current_min = int(self.time.minutes) % 1440
            if current_min >= end:
                self.queue_popup("TV", [self.fede.voice("Il programma è già finito.")])
                return

            remaining = end - current_min
            self._tv_advance_time(remaining)

            if kind == "cooking":
                unlearned = [r for r in RECIPES.keys() if r not in self.learned_recipes]
                if unlearned and random.random() < 0.75:
                    recipe = random.choice(unlearned)
                    self.learned_recipes.add(recipe)
                    self.queue_popup(
                        "TV",
                        [self.fede.voice(f"Ho guardato '{title}'. Ho imparato: {recipe}!")],
                    )
                else:
                    self.queue_popup(
                        "TV",
                        [self.fede.voice(f"Ho guardato '{title}'. Nessuna nuova ricetta.")],
                    )
                return

            if kind == "news":
                self._tv_show_news_slot(current_min)
                return

            # Programmi normali: relax proporzionale alla durata
            fru_delta = -0.10 * (remaining / 60.0)
            self.fede.add_frustrazione(fru_delta)
            self.queue_popup(
                "TV",
                [self.fede.voice(f"Ho guardato '{title}'.")],
            )
            return

        if action == "TV_STREAMPLUS":
            """Usa StreamPlus - Sottoscrizione a 15€/mese per guardare film"""
            if not self.streamplus_active:
                # Non ha ancora attivato - mostra messaggio di attivazione
                if self.bank.saldo >= 15.0:
                    choices = [
                        Choice("Attiva (15€/mese)", "TV_STREAMPLUS_ACTIVATE"),
                        Choice("Annulla", "CLOSE"),
                    ]
                    self.say(
                        "StreamPlus",
                        [
                            self.fede.voice("StreamPlus? Abbonamento a 15€ al mese."),
                            self.fede.voice("Guarda film illimitati. Interessante..."),
                        ],
                        choices,
                    )
                else:
                    self.queue_popup(
                        "StreamPlus",
                        [self.fede.voice("Non ho 15€. Forse più tardi.")],
                    )
            else:
                # Ha già attivato - guarda un film
                self.time.minutes += 120  # 2 ore di film
                self.fede.add_frustrazione(-0.15)
                self.say(
                    "StreamPlus",
                    [
                        self.fede.voice("Bene, sceggo un film... due ore di pura evasione."),
                        self.fede.voice("Il mondo può aspettare."),
                    ],
                )
            return

        if action == "TV_STREAMPLUS_ACTIVATE":
            """Attiva l'abbonamento a StreamPlus"""
            self.streamplus_active = True
            self.bank.withdraw(15.0, "StreamPlus abbonamento mensile")
            self.time.minutes += 120  # Guarda un film subito
            self.fede.add_frustrazione(-0.15)
            self.say(
                "StreamPlus",
                [
                    self.fede.voice("Ho attivato l'abbonamento! Adesso... mi merito un film."),
                    self.fede.voice("Due ore di relax. Niente di più bello al mondo."),
                ],
            )
            return

        if action == "TV_ZAPPING":
            self.dialogue.close()
            self.time.minutes += 25
            while self.time.minutes >= 1440:
                self.time.minutes -= 1440
                self.time.day = (self.time.day + 1) % 7
                self.fede.needs.meals_today = 0.0
                self.fede.needs.sleep_today_hours = 0.0
                self.time.last_forced_event_at_game_min = self.time.minutes

            # Check if during zapping we encounter Affari Tuoi
            if self.affari_tuoi_system.is_show_on_air():
                # 50% chance to stumble upon Affari Tuoi during zapping
                if random.random() < 0.5:
                    self.affari_tuoi_system.player_starts_watching(self.fede.region)

                    # Advance time to end of show (21:20)
                    show_end_minutes = (21 * 60) + 20  # 1280
                    minutes_today = self.time.minutes % 1440
                    if minutes_today < show_end_minutes:
                        self.time.minutes += show_end_minutes - minutes_today

                    # Show dialogue
                    region = self.affari_tuoi_system.state.player_region
                    prize = self.affari_tuoi_system.state.contestant_prize

                    if self.affari_tuoi_system.state.contestant_won:
                        self.say(
                            "Affari Tuoi",
                            [
                                self.fede.voice("C'è Affari Tuoi!"),
                                self.fede.voice(f"{region}! Ha vinto {prize}€!"),
                                self.fede.voice("Sti programmi ti assorbono..."),
                            ],
                        )
                    else:
                        self.say(
                            "Affari Tuoi",
                            [
                                self.fede.voice("C'è Affari Tuoi!"),
                                self.fede.voice(f"{region}... ha perso il pacco con {prize}€..."),
                                self.fede.voice("Sti programmi ti assorbono..."),
                            ],
                        )
                    return

            # Scrolla come il gabinetto/telefono
            if random.random() < 0.6:  # 60% di chance di avere effetto positivo
                self.fede.add_frustrazione(-0.05)
                self.say_fede("Guardo. E per un'ora il mondo non esiste")
            else:
                self.fede.add_frustrazione(0.02)
                self.say_fede("Guardo. Ma tutto è lo stesso")
            return

        # === COOKING ===
        if action == "INTERRUPT_COOKING":
            """Interrompi cottura prima del dovuto - cibo crudo mangiato subito con malus"""
            if self.cooking.cooking_item:
                # Il cibo è crudo perché tolto troppo presto
                raw_item = self.cooking.cooking_item
                raw_item.is_raw = True
                raw_item.is_hot = False

                # Mangia direttamente il cibo crudo (+2 fame, +25% frustrazione, bagno)
                self._eat_food_item(raw_item)
                self.cooking.is_cooking = False
            return

        if action == "COOKING_EAT_NOW":
            """Mangia subito il piatto cotto"""
            if self.cooking.cooking_item:
                self._eat_food_item(self.cooking.cooking_item)
                self.cooking.is_cooking = False
                # Pulisci i flag
                if hasattr(self.cooking, "_ready_popup_shown"):
                    delattr(self.cooking, "_ready_popup_shown")
                if hasattr(self.cooking, "_pop_up_burnt_shown"):
                    delattr(self.cooking, "_pop_up_burnt_shown")
            return

        if action == "COOKING_PUT_FRIDGE":
            """Metti il piatto in frigo"""
            if self.cooking.cooking_item:
                # Check fridge space limit (15 items max)
                if len(self.fridge.items) >= 15:
                    self.say_fede("Hai finito lo spazio in frigo! Butta qualcosa")
                    return
                self.fridge.add_item(self.cooking.cooking_item)
                self.say_fede(f"Ho messo {self.cooking.cooking_item.name} in frigo.")
                self.cooking.is_cooking = False
                # Pulisci i flag
                if hasattr(self.cooking, "_ready_popup_shown"):
                    delattr(self.cooking, "_ready_popup_shown")
                if hasattr(self.cooking, "_pop_up_burnt_shown"):
                    delattr(self.cooking, "_pop_up_burnt_shown")
            return

        if action == "PHONE_SAVES":
            self.open_phone_saves()
            return

        if action == "PHONE_SAVE_SLOT":
            slot = int(data)
            # Primo salvataggio non esiste? Salva. Altrimenti mostra menu
            existing = load_from_slot(slot)
            if existing:
                # Slot occupato - mostra opzioni
                choices = [
                    Choice("Sovrascrivi", "PHONE_SAVE_CONFIRM", slot),
                    Choice("Carica", "PHONE_LOAD_CONFIRM", slot),
                    Choice("Indietro", "PHONE_SAVES"),
                ]
                self.say(f"Slot {slot + 1}", ["Cosa vuoi fare?"], choices)
            else:
                # Slot vuoto - salva direttamente
                self.dialogue.close()
                self._save_persistent()
                payload = self._build_save_payload()
                if save_to_slot(payload, slot):
                    self.queue_popup("Smartphone", [self.fede.voice(f"Salvato in slot {slot + 1}")])
                else:
                    self.queue_popup("Smartphone", [self.fede.voice("Errore nel salvataggio")])
            return

        if action == "PHONE_SAVE_CONFIRM":
            slot = int(data)
            self.dialogue.close()
            self._save_persistent()
            payload = self._build_save_payload()
            if save_to_slot(payload, slot):
                self.queue_popup("Smartphone", [self.fede.voice(f"Sovrascritto slot {slot + 1}")])
            else:
                self.queue_popup("Smartphone", [self.fede.voice("Errore nel salvataggio")])
            return

        if action == "PHONE_LOAD_CONFIRM":
            slot = int(data)
            self.dialogue.close()
            data = load_from_slot(slot)
            if data:
                self._load_from_slot_data(data)
                self.queue_popup("Smartphone", [self.fede.voice(f"Caricato slot {slot + 1}")])
            else:
                self.queue_popup("Smartphone", [self.fede.voice("Errore nel caricamento")])
            return

        if action == "PHONE_SCROLL":
            mod = self._mods()
            self.time.minutes += 18

            # 20% chance di imparare una ricetta
            if random.random() < 0.20:
                unlearned = [r for r in RECIPES.keys() if r not in self.learned_recipes]
                if unlearned:
                    learned_recipe = random.choice(unlearned)
                    self.learned_recipes.add(learned_recipe)
                    self.say(
                        "Smartphone",
                        [self.fede.voice(f"Ehi, una ricetta: {learned_recipe}! La salvo")],
                        [Choice("Chiudi", "CLOSE")],
                    )
                    return

            if random.random() < mod["scroll_pos"]:
                self.fede.add_frustrazione(-0.04)
                self.say(
                    "Smartphone",
                    [
                        self.fede.voice(
                            random.choice(
                                [
                                    "Ok. Un attimo di vuoto",
                                    "Scorro. E il cervello fa meno rumore",
                                    "Basta poco per abbassare il volume",
                                ]
                            )
                        )
                    ],
                    [Choice("Chiudi", "CLOSE")],
                )
            else:
                self.fede.add_frustrazione(0.05)
                self.say(
                    "Smartphone",
                    [
                        self.fede.voice(
                            random.choice(
                                [
                                    "Che nervoso",
                                    "Mi avete già stancato",
                                    "Ma perché la gente deve essere così",
                                ]
                            )
                        )
                    ],
                    [Choice("Chiudi", "CLOSE")],
                )
            return

        # === CLEANING ===
        if action == "WINDOW_CLEAN":
            if self.window.dirt < 0.75:
                self.say_fede("È già decente")
                return
            self.window.dirt = clamp(self.window.dirt - 0.70, 0.0, 1.0)
            self.window.last_clean_day = self.time.day
            self.fede.add_frustrazione(-0.03)
            self.say_fede("Pulisco. E il mondo torna un filo più leggibile")
            return

        if action == "CLEAN_TABLE":
            if self.house.table_state() == "CLEAN":
                self.say_fede("È già pulito")
                return
            self.house.clean_table()
            self.fede.add_frustrazione(-0.06)
            self.say_fede("Pulisco. E per un attimo respiro")
            return

        # === BATHROOM ===
        if action == "GABINETTO_USE":
            self.dialogue.close()
            b_before = self.fede.needs.bathroom_level()
            self.fede.needs.bathroom_today = 0.0
            self.fede.add_frustrazione(-0.05)

            # Messaggio basato su quanto urgeva
            if b_before > 0.92:
                msg = "Aaaah. Adesso respiro"
            elif b_before > 0.72:
                msg = "Ok, almeno questo funziona"
            else:
                msg = "Fatto. Era prematuro ma fatto"
            self.say_fede(msg)
            return

        if action == "DOCCIA_USE":
            self.dialogue.close()
            mins = int(data)
            self.time.minutes += mins
            while self.time.minutes >= 1440:
                self.time.minutes -= 1440
                self.time.day = (self.time.day + 1) % 7
                self.fede.needs.meals_today = 0.0
                self.fede.needs.sleep_today_hours = 0.0
                self.time.last_forced_event_at_game_min = self.time.minutes

            hy_before = self.fede.needs.hygiene_level()
            self.fede.needs.hygiene_today = 1.0
            self.fede.add_frustrazione(-0.2)

            # Messaggio basato su durata e stato igiene
            if mins >= 15:
                if hy_before > 0.75:
                    msg = "Finalmente pulita. Mi sento umana di nuovo"
                else:
                    msg = "Bella doccia. Mi stacco la testa un attimo"
            else:
                if hy_before > 0.75:
                    msg = "Veloce, ma aiuta. Un po'"
                else:
                    msg = "Splash. Bastava"
            self.say_fede(msg)
            return

        if action == "GABINETTO_PIPI":
            self.dialogue.close()
            b_before = self.fede.needs.bathroom_level()
            self.fede.needs.bathroom_today = max(0.0, self.fede.needs.bathroom_today - 0.6)
            self.fede.add_frustrazione(-0.03)
            self.time.minutes += 2

            if b_before > 0.92:
                msg = "Aaaah. Liberato"
            elif b_before > 0.72:
                msg = "Ok, almeno questo funziona"
            else:
                msg = "Fatto. Serve meno che niente"
            self.say_fede(msg)
            return

        if action == "GABINETTO_CACCA":
            self.dialogue.close()
            b_before = self.fede.needs.bathroom_level()
            self.fede.needs.bathroom_today = 0.0
            self.fede.add_frustrazione(-0.05)
            self.time.minutes += 5

            if b_before > 0.92:
                msg = "Aaaah. Adesso respiro"
            elif b_before > 0.72:
                msg = "Ok, finalmente"
            else:
                msg = "Fatto. Era prematuro ma fatto"
            self.say_fede(msg)
            return

        if action == "GABINETTO_SCROLL":
            self.dialogue.close()
            self.fede.add_frustrazione(
                random.uniform(-0.04, 0.02)
            )  # Potrebbe migliorare o peggiorare l'umore
            self.time.minutes += random.randint(3, 8)

            # 20% chance di imparare una ricetta
            if random.random() < 0.20:
                unlearned = [r for r in RECIPES.keys() if r not in self.learned_recipes]
                if unlearned:
                    learned_recipe = random.choice(unlearned)
                    self.learned_recipes.add(learned_recipe)
                    self.say_fede(f"Aspetta... {learned_recipe}? Interessante. Salvo")
                    return

            msgs = [
                "Che disastro...",
                "Mi fa ridere. Almeno quello",
                "Non guardo più. Un inferno",
                "Cose interessanti. Tipo sempre",
                "Mi è passato il disagio? No.",
            ]
            self.say_fede(random.choice(msgs))
            return

        if action == "LAVANDINO_FACCIA":
            self.dialogue.close()
            self.fede.needs.hygiene_today = min(1.0, self.fede.needs.hygiene_today + 0.20)
            self.fede.add_frustrazione(-0.03)
            self.time.minutes += 2
            self.say_fede("Acqua fredda. Aiuta un po'")
            return

        if action == "LAVANDINO_MANI":
            self.dialogue.close()
            self.fede.needs.hygiene_today = min(1.0, self.fede.needs.hygiene_today + 0.15)
            self.fede.add_frustrazione(-0.02)
            self.time.minutes += 2
            self.say_fede("Pulite. Almeno qualcosa")
            return

        if action == "LAVANDINO_DENTI":
            self.dialogue.close()
            self.fede.needs.hygiene_today = min(1.0, self.fede.needs.hygiene_today + 0.25)
            self.fede.add_frustrazione(-0.04)
            self.time.minutes += 3
            self.say_fede("Puliti. Mi sento più umana")
            return

        if action == "LAVANDINO_SPECCHIO":
            self.dialogue.close()
            # Specchiati: 50/50 aumenta o diminuisce frustrazione
            mirror_effect = random.uniform(-0.08, 0.08)
            self.fede.add_frustrazione(mirror_effect)
            self.time.minutes += 1

            if mirror_effect > 0:
                msgs = [
                    "Sono uno schifo. Davvero.",
                    "Non mi riconosco più",
                    "Che delusione",
                    "Mi odio. Così, a prima vista",
                ]
                self.say_fede(random.choice(msgs))
            else:
                msgs = [
                    "Accettabile. Vado avanti",
                    "Poteva andare peggio",
                    "Non è male, dai",
                    "Mi piaccio oggi. Strano",
                ]
                self.say_fede(random.choice(msgs))
            return

        # === FOOD / COOKING ===
        if action == "FRIDGE_EAT":
            idx = int(data)
            if idx < 0 or idx >= len(self.fridge.items):
                self.say_fede("Non trovo niente")
                return
            it = self.fridge.items.pop(idx)
            self._eat_food_item(it)
            return

        if action == "PANTRY_EAT":
            idx = int(data)
            if idx < 0 or idx >= len(self.pantry.items):
                self.say_fede("Non trovo niente")
                return
            it = self.pantry.items.pop(idx)
            self._eat_food_item(it)
            return

        if action == "TAKE_COOKED_PLATE":
            """Prendi il piatto cotto dal piano cottura"""
            if not self.cooking.is_cooking or not self.cooking.cooking_item:
                self.say_fede("Non c'è niente da prendere")
                return

            elapsed = self.time.minutes - self.cooking.start_time_game_min
            if elapsed < 10.0:
                self.say_fede("Non è ancora pronto!")
                return

            if elapsed >= 20.0:
                self.say_fede("È bruciato! Non lo posso mangiare.")
                return

            # Piatto è pronto e buono
            cooked_item = self.cooking.cooking_item
            self.cooking.is_cooking = False
            self.cooking.cooking_item = None

            # Reset dei flag di pop-up
            if hasattr(self.cooking, "_pop_up_ready_shown"):
                delattr(self.cooking, "_pop_up_ready_shown")
            if hasattr(self.cooking, "_pop_up_burnt_shown"):
                delattr(self.cooking, "_pop_up_burnt_shown")

            # Salva il piatto in una variabile temporanea per il dialogo
            self._temp_cooked_item = cooked_item

            # Mostra scelta: mangia o metti in frigo
            choices = [
                Choice("Mangia", "PICK_COOKED_EAT"),
                Choice("Metti in frigo", "PICK_COOKED_STORE"),
            ]
            self.say("Piatto Cotto", [self.fede.voice("Cosa faccio del piatto?")], choices)
            return

        if action == "PICK_COOKED_EAT":
            if not hasattr(self, "_temp_cooked_item"):
                return
            cooked_item = self._temp_cooked_item
            self.dialogue.close()
            self._eat_food_item(cooked_item)
            self.cooking.add_dirt(1)  # Piano cottura si sporca
            delattr(self, "_temp_cooked_item")
            return

        if action == "PICK_COOKED_STORE":
            if not hasattr(self, "_temp_cooked_item"):
                return
            cooked_item = self._temp_cooked_item
            self.fridge.items.insert(0, cooked_item)
            self.say_fede(f"Ho messo {cooked_item.name} in frigo")
            self.cooking.add_dirt(1)  # Piano cottura si sporca
            delattr(self, "_temp_cooked_item")
            return

        if action == "FRIDGE_MENU_EAT":
            """Mostra gli alimenti commestibili nel frigo"""
            if not self.fridge.items:
                if not self.rare.seen("rare_fridge_empty_first"):
                    self.rare.mark("rare_fridge_empty_first")
                    self.queue_popup("Federica", [self.fede.voice("Ok. È vuoto davvero")])
                self.say_fede("Il frigo è vuoto")
                return

            choices: list[Choice] = []
            for idx, it in enumerate(self.fridge.items):
                # Mostra solo cibi che non sono raw (piatti già cotti) o ingredienti commestibili crudi
                if not it.is_raw or it.name in RAW_EDIBLE_INGREDIENTS:
                    q = it.effective_quality(self.time.minutes)
                    qlab = ["bassa", "media", "alta"][q]
                    owner_label = ""
                    try:
                        if (
                            hasattr(it, "owner")
                            and it.owner
                            and it.owner != getattr(self.fede, "name", "")
                        ):
                            owner_label = f" — di {it.owner}"
                    except Exception as e:
                        logger.exception(
                            "Failed reading owner for fridge eat item %s: %s",
                            getattr(it, 'name', None),
                            e,
                            exc_info=True,
                        )
                        owner_label = ""
                    choices.append(
                        Choice(f"{it.name} ({qlab}){owner_label}", "FRIDGE_EAT_ITEM", idx)
                    )

            if not choices:
                self.say_fede("Non c'è nulla di commestibile")
                return

            choices.append(Choice("Indietro", "FRIDGE_MENU_BACK"))
            self.say("Mangia", ["Cosa scegli?"], choices)
            return

        if action == "FRIDGE_EAT_ITEM":
            idx = int(data)
            if idx < 0 or idx >= len(self.fridge.items):
                self.say_fede("Non riesco a prenderlo")
                return
            it = self.fridge.items.pop(idx)
            self._eat_food_item(it)
            return

        if action == "FRIDGE_MENU_COOK":
            """Mostra opzioni di cottura: Spadella o Ricetta"""
            choices: list[Choice] = [
                Choice("Spadella", "FRIDGE_MENU_COOK_PAN"),
                Choice("Ricetta", "FRIDGE_MENU_COOK_RECIPE"),
                Choice("Indietro", "FRIDGE_MENU_BACK"),
            ]
            self.say("Cucina", ["Che cosa fai?"], choices)
            return

        if action == "FRIDGE_MENU_COOK_PAN":
            """Mostra ingredienti cucinabili in spadella (Pollo, Carne)"""
            choices: list[Choice] = []
            cookable_ingredients = ["Pollo", "Carne Bovina", "Uova (6)"]

            for ing_name in cookable_ingredients:
                count = self._count_ingredient_in_storage(ing_name)
                if count > 0:
                    choices.append(Choice(f"Cucina {ing_name}", "FRIDGE_COOK_PAN_START", ing_name))

            if not choices:
                self.say_fede("Non hai ingredienti per la spadella")
                return

            choices.append(Choice("Indietro", "FRIDGE_MENU_BACK"))
            self.say("Spadella", ["Cosa cucini?"], choices)
            return

        if action == "FRIDGE_COOK_PAN_START":
            ing_name = data
            self.dialogue.close()
            self._cook_pan_item(ing_name)
            return

        if action == "FRIDGE_MENU_COOK_RECIPE":
            """Mostra ricette disponibili"""
            self.dialogue.close()
            self.show_recipes_menu()
            return

        if action == "FRIDGE_MENU_BACK":
            """Torna al menù principale del frigo"""
            self.dialogue.close()
            if self.fede.body and self.objects:
                frigo = next((o for o in self.objects if o["id"] == "frigo"), None)
                if frigo and self.fede.body.colliderect(
                    pygame.Rect(
                        frigo["rect"].x - 50,
                        frigo["rect"].y - 50,
                        frigo["rect"].width + 100,
                        frigo["rect"].height + 100,
                    )
                ):
                    # Ritorna al menù frigo
                    self.handle_object_interaction("frigo")
            return

        if action == "FRIDGE_MENU_STORE":
            """Mostra ingredienti in inventario da posare nel frigo"""
            if not self.fede.inventory:
                self.say_fede("Non ho niente in mano")
                return

            # Filtra solo FoodItem, non oggetti come chiavi o portafoglio
            food_items = [
                (idx, item)
                for idx, item in enumerate(self.fede.inventory)
                if isinstance(item, FoodItem)
            ]

            if not food_items:
                self.say_fede("Non ho ingredienti in mano")
                return

            choices: list[Choice] = []
            for idx, item in food_items:
                owner_label = ""
                try:
                    owner = getattr(item, "owner", None)
                    if owner and owner != getattr(self.fede, "name", ""):
                        owner_label = f" — di {owner}"
                except Exception as e:
                    logger.exception(
                        "Failed reading owner for inventory item %s: %s",
                        getattr(item, 'name', None),
                        e,
                    )
                    owner_label = ""
                choices.append(
                    Choice(f"Posiziona {item.name}{owner_label}", "INVENTORY_STORE_FRIDGE", idx)
                )

            choices.append(Choice("Indietro", "FRIDGE_MENU_BACK"))
            self.say("Posiziona nel frigo", ["Quale ingrediente?"], choices)
            return

        if action == "FRIDGE_TAKE":
            idx = int(data)
            if idx < 0 or idx >= len(self.fridge.items):
                self.say_fede("Non riesco a prenderlo")
                return
            it = self.fridge.items.pop(idx)
            self.fede.inventory.append(it)
            self.say_fede(f"Ho preso {it.name}")
            return

        if action == "INVENTORY_STORE_FRIDGE":
            idx = int(data)
            if idx < 0 or idx >= len(self.fede.inventory):
                self.say_fede("Non c'è niente")
                return
            it = self.fede.inventory[idx]

            # Blocca gli oggetti non commestibili (Item) - solo FoodItem nel frigo
            if not isinstance(it, FoodItem):
                self.say_fede(f"Non puoi mettere {it.name} nel frigo!")
                return

            self.fede.inventory.pop(idx)
            self.fridge.items.append(it)
            self.say_fede(f"Ho rimesso in frigo {it.name}")
            return

        if action == "STOVE_COOK":
            recipe_name = data
            self.dialogue.close()
            self._cook_on_stove(recipe_name)
            return

        if action == "SHOW_MISSING_INGREDIENTS":
            recipe_name = data
            missing = self._get_missing_ingredients(recipe_name)
            missing_str = ", ".join(missing)
            self.say_fede(f"Non puoi :( Mancano: {missing_str}")
            return

        if action == "EAT_COOKED":
            cooked_item = data
            if not isinstance(cooked_item, FoodItem):
                return
            self.dialogue.close()
            self._eat_food_item(cooked_item)
            return

        if action == "STORE_COOKED":
            cooked_item = data
            if not isinstance(cooked_item, FoodItem):
                return
            self.fridge.items.insert(0, cooked_item)
            self.say_fede(f"Ho messo {cooked_item.name} in frigo")
            return

        if action == "SHOW_RECIPES":
            self.show_recipes_menu()
            return

        if action == "SHOW_RECIPE_INGREDIENTS":
            recipe_name = data
            if recipe_name:
                self.show_recipe_ingredients(recipe_name)
            return

        if action == "COOK_RECIPE":
            recipe_name = data
            if recipe_name:
                self.select_recipe_ingredients(recipe_name)
            return

        if action == "RECIPE_SELECT_START":
            recipe_name = data
            if recipe_name:
                # Inizia selezione manuale ingredienti
                self._recipe_ingredients_selector(recipe_name)
            return

        if action == "RECIPE_SELECT_ING":
            recipe_name, ing_name, qty_needed = data

            # Aggiorna lo stato della selezione
            if hasattr(self, "_recipe_selector_state"):
                state = self._recipe_selector_state
                if state["recipe_name"] == recipe_name:
                    state["selected_ingredients"].append((ing_name, qty_needed))
                    state["current_idx"] += 1
                    self._recipe_ingredients_selector(recipe_name)
            return

        if action == "SELECT_RECIPE_INGREDIENTS":
            recipe_name = data
            if recipe_name:
                # Apri selezione manuale ingredienti
                self._recipe_ingredients_selector(recipe_name)
            return

        # === DELIVERY / STORAGE ===
        if action == "DELIVERY_EAT_NOW":
            item: FoodItem = data
            if self.delivery.active and self.delivery.arrived and (not self.delivery.lost):
                self.delivery.picked_up = True
                self.delivery.active = False
            wait = max(0.0, self.real_elapsed - self.delivery.arrived_at_real)
            self.fede.add_frustrazione(-0.10 if wait < 2.0 else -0.05)
            self._eat_food_item(item)
            return

        if action == "DELIVERY_OPEN_PACCO":
            item_name = str(data)
            if self.delivery.active and self.delivery.arrived and (not self.delivery.lost):
                self.delivery.picked_up = True
                self.delivery.active = False
            self._apply_altro_delivery_effect(item_name)
            return

        if action == "SPESA_STORE_ITEM":
            item_name, qty, chosen_storage = data
            correct_storage = FOOD_STORAGE_LOCATIONS.get(item_name, "fridge")

            # Traccia i wrong placements
            if chosen_storage != correct_storage:
                if item_name not in self.delivery.spesa_wrong_placements:
                    self.delivery.spesa_wrong_placements[item_name] = 0
                self.delivery.spesa_wrong_placements[item_name] += 1

            # Check space limits before adding
            if chosen_storage == "fridge" and len(self.fridge.items) + qty > 15:
                self.say_fede("Hai finito lo spazio in frigo! Butta qualcosa prima")
                return
            elif chosen_storage == "pantry" and len(self.pantry.items) + qty > 15:
                self.say_fede("Hai finito lo spazio in dispensa! Butta qualcosa prima")
                return

            # Crea gli FoodItem per la quantità
            for _ in range(qty):
                item = FoodItem(
                    name=item_name,
                    nutrition=0.5,  # Default nutrition
                    created_game_min=self.time.minutes,
                    base_quality=int(self.delivery.quality),
                    source="delivery",
                    stored_in_fridge=(chosen_storage == "fridge"),
                    correct_storage=correct_storage,
                    is_raw=True,  # Gli ingredienti della spesa sono crudi
                )

                # Metti negli items corretti
                if chosen_storage == "fridge":
                    self.fridge.items.insert(0, item)
                else:
                    self.pantry.items.insert(0, item)

            # NO feedback - silenzioso

            # Passa al prossimo ingrediente
            self.delivery.spesa_current_index += 1
            self._organize_spesa_minigame()
            return

        if action == "DELIVERY_STORE_FRIDGE":
            item: FoodItem = data
            if self.delivery.active and self.delivery.arrived and (not self.delivery.lost):
                self.delivery.picked_up = True
                self.delivery.active = False

            # Determine where to store based on item's correct_storage location
            if item.correct_storage == "pantry":
                # Check pantry space limit (15 items max)
                if len(self.pantry.items) >= 15:
                    self.say_fede("Hai finito lo spazio in dispensa! Butta qualcosa")
                    return
                item.stored_in_fridge = False
                self.pantry.items.insert(0, item)
                self.say_fede("Lo metto in dispensa. Al sicuro dal freddo")
            else:
                # Check fridge space limit (15 items max)
                if len(self.fridge.items) >= 15:
                    self.say_fede("Hai finito lo spazio in frigo! Butta qualcosa")
                    return
                item.stored_in_fridge = True
                self.fridge.items.insert(0, item)
                self.say_fede("Lo metto in frigo. Rimando come se fossi una persona sana")

            self.fede.add_frustrazione(-0.02)
            return

        # === REST ===
        if action == "WAIT":
            mins = int(data)
            self.time.minutes += mins
            while self.time.minutes >= 1440:
                self.time.minutes -= 1440
                self.time.day = (self.time.day + 1) % 7
                self.fede.needs.meals_today = 0.0
                self.fede.needs.sleep_today_hours = 0.0
                self.time.last_forced_event_at_game_min = self.time.minutes
            self.fede.add_frustrazione(-mins * 0.001)  # Rilassarsi riduce frustrazione
            self.dialogue.close()

            # Personalized message based on duration
            if mins >= 60:
                msg = self.fede.voice("Un'ora. La testa fa meno rumore. Poco, ma aiuta.")
            else:
                msg = self.fede.voice("Quindici minuti. Il peso scende. Per un attimo.")
            self.queue_popup("Divano", [msg])
            return

        if action == "DIVANO_REST":
            mins = int(data)
            self.time.minutes += mins
            while self.time.minutes >= 1440:
                self.time.minutes -= 1440
                self.time.day = (self.time.day + 1) % 7
                self.fede.needs.meals_today = 0.0
                self.fede.needs.sleep_today_hours = 0.0
                self.time.last_forced_event_at_game_min = self.time.minutes
            self.fede.add_frustrazione(-mins * 0.0015)  # Riposare riduce frustrazione
            self.dialogue.close()

            if mins >= 60:
                msg = self.fede.voice("Un'ora. La testa fa meno rumore. Poco, ma aiuta.")
            else:
                msg = self.fede.voice("Quindici minuti. Il peso scende. Per un attimo.")
            self.queue_popup("Divano", [msg])
            return

        if action == "DIVANO_TV":
            # Mostra menu TV con canali disponibili
            choices = [
                Choice("Notizie", "TV_NEWS"),
                Choice("Lotto", "TV_LOTTO"),  # Sempre disponibile per testing
                Choice("Canale 1 (Palinsesto)", "TV_CHANNEL", 1),
                Choice("Canale 2 (Palinsesto)", "TV_CHANNEL", 2),
                Choice("Canale 3 (Palinsesto)", "TV_CHANNEL", 3),
                Choice("Usa StreamPlus", "TV_STREAMPLUS"),
            ]

            # Add Affari Tuoi if show is on air (20:30-21:20)
            if self.affari_tuoi_system.is_show_on_air():
                choices.append(Choice("Affari Tuoi", "TV_AFFARI_TUOI"))

            choices.append(Choice("Zapping (scrolla)", "TV_ZAPPING"))
            choices.append(Choice("Spegni", "CLOSE"))

            self.say(
                "TV",
                [self.fede.voice("Accendo la TV. Vediamo cosa c'è.")],
                choices,
            )
            return

        if action == "DIVANO_MUSIC":
            self.dialogue.close()
            self.time.minutes += 18
            while self.time.minutes >= 1440:
                self.time.minutes -= 1440
                self.time.day = (self.time.day + 1) % 7
                self.fede.needs.meals_today = 0.0
                self.fede.needs.sleep_today_hours = 0.0
                self.time.last_forced_event_at_game_min = self.time.minutes

            # Musica ha sempre effetto positivo
            self.fede.add_frustrazione(-0.07)
            msgs = [
                "Musica. Il silenzio sparisce",
                "Canzoni. Qualcuno capisce. Un poco",
                "Note. Il battito rallenta",
                "Ritmo. La mente respira",
            ]
            self.say_fede(random.choice(msgs))
            return

        if action == "SLEEP":
            hours = int(data)
            minutes_slept = hours * 60

            # Mostra riassunto giornata prima di dormire (solo se dormi ≥4 ore)
            if hours >= 4:
                self._show_day_summary()

            # Durante il sonno i bisogni decadono a metà velocità
            self.needs_system.update_needs(minutes_slept * 0.5)

            start_day = self.time.day
            start_minutes = self.time.minutes

            self.time.minutes += minutes_slept
            while self.time.minutes >= 1440:
                self.time.minutes -= 1440
                self.time.day = (self.time.day + 1) % 7
                self.fede.needs.meals_today = 0.0
                self.fede.needs.sleep_today_hours = 0.0
                self.time.last_forced_event_at_game_min = self.time.minutes

            end_day = self.time.day
            end_minutes = self.time.minutes
            self._process_lottery_draws_between(start_day, start_minutes, end_day, end_minutes)
            self.fede.add_sleep(hours)
            self.fede.add_frustrazione(-0.05 * hours)  # Dormi riduce frustrazione
            self.dialogue.close()
            self.delivery_system.miss_delivery_due_to_sleep()

            # Autosave notturno (solo se dormi ≥4 ore)
            if hours >= 4:
                self._save_game(0)  # Slot 1 autosave

            # Personalized message based on sleep duration
            if hours >= 8:
                msg = self.fede.voice("Otto ore. Mi sento quasi umana. Quasi.")
            elif hours >= 4:
                msg = self.fede.voice("Quattro ore. Non è niente, ma è qualcosa.")
            else:
                msg = self.fede.voice(
                    "Un'ora. Un respiro. Quando torno a stare qui, sappi che è colpa tua."
                )
            self.queue_popup("Letto", [msg])

            if (
                is_night(self.time.minutes)
                and hours >= 8
                and self.fede.needs.frustrazione > 1.2
                and (not self.rare.seen("rare_insomnia_first"))
            ):
                self.rare.mark("rare_insomnia_first")
                self.queue_popup("Federica", [self.fede.voice("Mi giro e mi rigiro. Non parte")])
            return

        # === MISC / OTHER ===
        if action == "CLEAN_COOKING_PAN":
            """Pulisci il piano cottura"""
            if self.cooking.dirt_points == 0:
                self.say_fede("È già pulito")
                return

            self.cooking.clean()
            self.dialogue.close()
            self.say_fede("Ho pulito il piano cottura. Ora brilla")
            return

        if action == "THROW_BURNT_FOOD":
            """Butta il cibo bruciato"""
            idx = int(data)
            if idx < 0 or idx >= len(self.fede.inventory):
                self.say_fede("Non trovo il cibo bruciato")
                return
            item = self.fede.inventory.pop(idx)
            self.dialogue.close()
            self.say_fede(f"Butto {item.name}. Che peccato... o forse no")
            return

        if action == "EXIT_DOOR":
            # Menu uscita: palestra, corsa, passeggiata, etc.
            choices = []

            # Palestra option
            if self.gym_system.membership.is_active:
                choices.append(Choice("Vai in palestra", "EXIT_DOOR_GYM"))
            else:
                choices.append(Choice("Cerca palestra (€70)", "EXIT_DOOR_GYM_BUY"))

            # Outdoor activities (sempre disponibili)
            choices.append(Choice("Corri nel parco (30 min)", "EXIT_DOOR_RUN"))
            choices.append(Choice("Passeggia (15 min)", "EXIT_DOOR_WALK"))
            choices.append(Choice("Torna dentro", "CLOSE"))

            self.say(
                "Fuori",
                [self.fede.voice("Dove vado?")],
                choices,
            )
            return

        if action == "EXIT_DOOR_GYM_BUY":
            # Buy gym membership
            success, msg = self.gym_system.buy_membership(game_day=self.time.day)
            self.say_fede(msg, [Choice("Chiudi", "CLOSE")])
            return

        if action == "EXIT_DOOR_GYM":
            # Show gym activity menu
            if not self.gym_system.membership.is_active:
                self.say_fede("Non ho l'abbonamento alla palestra!", [Choice("Chiudi", "CLOSE")])
                return

            activities = list(self.gym_system.available_activities.values())
            choices = []

            # Filter by categories for easier navigation
            cardio_acts = [a for a in activities if a.activity_type.name == "CARDIO"]
            strength_acts = [a for a in activities if a.activity_type.name == "STRENGTH"]
            flex_acts = [a for a in activities if a.activity_type.name == "FLEXIBILITY"]
            sport_acts = [a for a in activities if a.activity_type.name == "SPORTS"]

            # Add first few options from each category
            for act in cardio_acts[:3]:
                choices.append(
                    Choice(f"{act.name} ({int(act.duration_minutes)}m)", "GYM_ACTIVITY", act.name)
                )
            for act in strength_acts[:2]:
                choices.append(
                    Choice(f"{act.name} ({int(act.duration_minutes)}m)", "GYM_ACTIVITY", act.name)
                )
            for act in flex_acts[:1]:
                choices.append(
                    Choice(f"{act.name} ({int(act.duration_minutes)}m)", "GYM_ACTIVITY", act.name)
                )

            choices.append(Choice("Torna a casa", "CLOSE"))

            self.say(
                "Palestra",
                [self.fede.voice("Sono in palestra. Cosa faccio?")],
                choices,
            )
            return

        if action == "GYM_ACTIVITY":
            activity_name = data
            success, msg = self.gym_system.do_activity(
                activity_name=activity_name, game_day=self.time.day
            )

            if success:
                # Advance time
                activity = self.gym_system.available_activities.get(activity_name)
                if activity:
                    self.time.minutes += activity.duration_minutes

                    # Palestra: -0% igiene (rimane pulito), -30 min sonno, -0.4 pasti
                    self.fede.needs.hygiene_today = max(0.0, self.fede.needs.hygiene_today - 0.0)
                    self.fede.needs.sleep_today_hours = max(
                        0.0, self.fede.needs.sleep_today_hours - 0.5
                    )
                    self.fede.needs.meals_today = max(0.0, self.fede.needs.meals_today - 0.4)

                    self.say_fede(f"{msg} Torno a casa.", [Choice("Chiudi", "CLOSE")])
            else:
                self.say_fede(msg, [Choice("Chiudi", "CLOSE")])
            return

        if action == "EXIT_DOOR_RUN":
            # Free outdoor run (30 min, less effective than gym)
            if self.fede.needs.hunger_level() < 0.3:
                self.say_fede("Ho troppo fame per correre!", [Choice("Chiudi", "CLOSE")])
                return

            # Simple run: costs energy, gives health, reduces frustration
            self.time.minutes += 30.0
            self.fede.add_frustrazione(-3.0)

            # Corsa: -50% igiene, -20 min sonno, -0.3 pasti
            self.fede.needs.hygiene_today = max(0.0, self.fede.needs.hygiene_today - 0.50)
            self.fede.needs.sleep_today_hours = max(0.0, self.fede.needs.sleep_today_hours - 0.33)
            self.fede.needs.meals_today = max(0.0, self.fede.needs.meals_today - 0.3)

            self.say_fede(
                random.choice(
                    [
                        "Una corsa nel parco. Mi serviva! ✓",
                        "30 minuti di corsa. Respiro. ✓",
                        "Corro, sudo, torno. Meglio. ✓",
                    ]
                ),
                [Choice("Chiudi", "CLOSE")],
            )
            return

        if action == "EXIT_DOOR_WALK":
            # Short walk (15 min, relaxing)
            self.time.minutes += 15.0
            self.fede.add_frustrazione(-1.5)

            # Passeggiata: -7% igiene, -3 min sonno, -0.1 pasti
            self.fede.needs.hygiene_today = max(0.0, self.fede.needs.hygiene_today - 0.07)
            self.fede.needs.sleep_today_hours = max(0.0, self.fede.needs.sleep_today_hours - 0.05)
            self.fede.needs.meals_today = max(0.0, self.fede.needs.meals_today - 0.1)

            self.say_fede(
                random.choice(
                    [
                        "Una passeggiata. Mi schiarisco le idee.",
                        "15 minuti fuori. Va bene così.",
                        "Cammino, guardo, torno.",
                    ]
                ),
                [Choice("Chiudi", "CLOSE")],
            )
            return

        if action == "RUMORI_CHECK":
            self.fede.add_frustrazione(-0.02)
            self.say_fede("Controllo. Niente. Però adesso lo so")
            return

        if action == "BLACKOUT_SEARCH":
            if self.blackout_timer > 0:
                self.fede.add_frustrazione(-0.03)
                self.say_fede("Trovo una candela. Va bene così")
            else:
                self.say_fede("La luce è già tornata")
            return

        if action == "DISHES_CHAT":
            self.fede.add_frustrazione(0.02)
            self.say(
                "Gruppo casa",
                [self.fede.voice("Scrivo: 'Raga, il tavolo/piatti'.")],
                [Choice("Chiudi", "CLOSE")],
            )
            return

        if action == "DISHES_IGNORE":
            st = self.house.table_state()
            self.fede.add_frustrazione(0.06 if st == "CRUST" else 0.03)
            self.say_fede("Faccio finta di niente. Ma me la segno")
            return

        if action == "PACCO_OPEN":
            self.fede.add_frustrazione(0.02)
            self.say(
                "Porta",
                [self.fede.voice("Solo carta. Un vuoto apposta")],
                [Choice("Chiudi", "CLOSE")],
            )
            return

        if action == "PACCO_CHECK":
            self.fede.add_frustrazione(-0.02)
            self.say(
                "Porta",
                [self.fede.voice("Etichetta strappata. Non è un errore")],
                [Choice("Chiudi", "CLOSE")],
            )
            return

        if action == "FESTA_ENDURE":
            self.fede.add_frustrazione(0.06)
            self.say_fede("Mi tappo. Spero basti")
            return

        if action == "FESTA_KNOCK":
            self.fede.add_frustrazione(0.03)
            self.say_fede("Busso. E mi sento ridicola")
            return

        if action == "FESTA_ADMIN":
            self.fede.add_frustrazione(0.05)
            self.say_fede("Segnalo. E aspetto che qualcuno risponda")
            return

        self.say_fede("Non succede niente")

    # -----------------------------
    # Level Selection Menu
    # -----------------------------
    def show_level_select_menu(self) -> int:
        """
        Mostra il menu di selezione del livello.
        Ritorna il numero del livello selezionato (1-10).
        """
        selected = 2  # Default è 3, ma 0-indexed = 2
        selecting = True

        while selecting:
            self.screen.fill(BG)

            # Titolo
            title = self.big.render("CONVIVIO - Scegli un Livello", True, TEXT)
            title_rect = title.get_rect(center=(self.W // 2, 60))
            self.screen.blit(title, title_rect)

            # Sottotitolo
            subtitle = self.font.render(
                "Ogni livello ha un protagonista diverso, una casa diversa, e coinquilini diversi",
                True,
                MUTED,
            )
            subtitle_rect = subtitle.get_rect(center=(self.W // 2, 110))
            self.screen.blit(subtitle, subtitle_rect)

            # Griglia livelli (2 colonne, 5 righe)
            level_y = 170
            for i in range(10):
                level_data = LEVELS[i]
                level_num = level_data.level_num
                is_selected = i == selected

                # Posiziona in griglia
                col = i % 2
                row = i // 2
                level_x = 100 + col * (self.W // 2 + 50)
                level_y_actual = level_y + row * 140

                # Colore sfondo
                box_color = (100, 150, 200) if is_selected else (60, 60, 70)
                border_color = (255, 255, 100) if is_selected else (150, 150, 160)

                box = pygame.Rect(level_x, level_y_actual, 450, 130)
                pygame.draw.rect(self.screen, box_color, box)
                pygame.draw.rect(self.screen, border_color, box, 3 if is_selected else 1)

                # Testo
                level_label = self.font.render(f"Livello {level_num}", True, TEXT)
                protagonist_text = self.font.render(
                    f"Protagonista: {level_data.protagonist.name}", True, TEXT
                )
                location_text = self.font.render(f"📍 {level_data.location_name}", True, MUTED)
                roommates_text = self.font.render(
                    f"Coinquilini: {level_data.num_roommates}", True, MUTED
                )

                self.screen.blit(level_label, (level_x + 10, level_y_actual + 8))
                self.screen.blit(protagonist_text, (level_x + 10, level_y_actual + 32))
                self.screen.blit(location_text, (level_x + 10, level_y_actual + 54))
                self.screen.blit(roommates_text, (level_x + 10, level_y_actual + 76))

            # Istruzioni
            instructions = self.font.render("↑↓←→ Seleziona | ENTER Inizia | ESC Esci", True, MUTED)
            instructions_rect = instructions.get_rect(center=(self.W // 2, self.H - 40))
            self.screen.blit(instructions, instructions_rect)

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 3  # Default se chiude
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return 3  # Default se annulla
                    elif event.key == pygame.K_UP:
                        selected = max(0, selected - 2)
                    elif event.key == pygame.K_DOWN:
                        selected = min(9, selected + 2)
                    elif event.key == pygame.K_LEFT:
                        selected = max(0, selected - 1)
                    elif event.key == pygame.K_RIGHT:
                        selected = min(9, selected + 1)
                    elif event.key == pygame.K_RETURN:
                        selecting = False

            self.clock.tick(FPS)

        return selected + 1  # Ritorna 1-indexed

    # -----------------------------
    # QoL Helper Methods
    # -----------------------------
    def open_inventory(self) -> None:
        """Shortcut per aprire il menu borsa (inventario)."""
        self.open_inventory_menu()

    def show_stats_popup(self) -> None:
        """Mostra statistiche dettagliate del personaggio."""
        lines = [
            f"📊 Statistiche di {self.fede.name}\n",
            f"💰 Soldi: {self.bank.saldo:.2f}€",
            f"🍽️ Pasti oggi: {self.fede.needs.meals_today:.1f}",
            f"😴 Ore sonno oggi: {self.fede.needs.sleep_today_hours:.1f}h",
            f"😤 Frustrazione: {self.fede.needs.frustrazione:.2f}",
            f"🏠 Affitto: {self.rent.affitto:.0f}€/mese",
            "",
            f"📅 Giorno: {DAYS[self.time.day]}",
            f"🕐 Ora: {fmt_time(self.time.minutes)}",
            f"🌡️ Meteo: {self.weather.kind}",
        ]

        # Aggiungi malattie attive se presenti
        if hasattr(self.fede, "health") and self.fede.health.diseases:
            lines.append("\n🏥 Malattie attive:")
            for disease in self.fede.health.diseases:
                lines.append(f"  • {disease.name}")

        choices = [Choice("Chiudi", "CLOSE")]
        self.say("Statistiche", lines, choices)

    def _show_day_summary(self) -> None:
        """Mostra riassunto della giornata prima di dormire."""
        lines = [
            f"📅 Fine giornata - {DAYS[self.time.day]}\n",
            "Resoconto:",
        ]

        # Movimento bancario giornaliero
        if self.bank.history:
            # Calcola movimenti di oggi
            today_transactions = [(amt, reason) for t, amt, reason in self.bank.history[-10:]]
            total_in = sum(amt for amt, _ in today_transactions if amt > 0)
            total_out = abs(sum(amt for amt, _ in today_transactions if amt < 0))

            if total_in > 0:
                lines.append(f"💰 Entrate: +{total_in:.2f}€")
            if total_out > 0:
                lines.append(f"💸 Uscite: -{total_out:.2f}€")
            lines.append(f"💵 Saldo: {self.bank.saldo:.2f}€")

        # Bisogni attuali
        lines.append(f"\n🍽️ Pasti consumati: {self.fede.needs.meals_today:.1f}")
        lines.append(f"😴 Ore dormite: {self.fede.needs.sleep_today_hours:.1f}h")

        # Lotteria
        if self.lottery.winning_history and self.lottery.winning_history[-1][0] == self.time.day:
            last_day, matches, winnings, _ = self.lottery.winning_history[-1]
            if matches > 0:
                lines.append(f"\n🎰 Lotteria: {matches} numeri! +{winnings:.0f}€")

        choices = [Choice("Continua", "CLOSE")]
        self.say("Riassunto Giornata", lines, choices)

    def _save_game(self, slot: int) -> None:
        """Salva il gioco nello slot specificato."""
        self._save_persistent()
        payload = self._build_save_payload()
        if save_to_slot(payload, slot):
            # Salvataggio riuscito (messaggio già mostrato in main)
            pass
        else:
            self.queue_popup("Errore", [self.fede.voice("Salvataggio fallito.")])

    # -----------------------------
    # Loop
    # -----------------------------
    def run(self) -> None:
        """Main game loop with Intent-based architecture (Phase 7M).

        Central game loop implementing the Intent pattern:
        - Collects Intent from systems via systems_registry.update_all()
        - Applies Intent via intent_router.apply_batch()
        - Cleaner separation between logic and orchestration

        Once validated, this will replace run().
        """
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.real_elapsed += dt

            # Pause handling (unchanged)
            if self.paused:
                for e in pygame.event.get():
                    if e.type == pygame.QUIT:
                        self._save_persistent()
                        return
                    if e.type == pygame.KEYDOWN:
                        if e.key == pygame.K_ESCAPE:
                            self.paused = False
                        elif e.key == pygame.K_UP:
                            self.pause_sel = max(0, self.pause_sel - 1)
                        elif e.key == pygame.K_DOWN:
                            self.pause_sel = min(3, self.pause_sel + 1)
                        elif e.key == pygame.K_RETURN:
                            if self.pause_sel == 0:
                                self.paused = False
                            elif self.pause_sel == 1:
                                self._show_relationships_menu()
                            elif self.pause_sel == 2:
                                self._show_stats_menu()
                            elif self.pause_sel == 3:
                                self._save_persistent()
                                self.running = False
                                return
                self._render()
                continue

            dt_game_minutes = dt * GAME_MINUTES_PER_REAL_SECOND
            self.time.minutes += dt_game_minutes

            # Day transitions (unchanged)
            if self.time.minutes >= 1440:
                self.time.minutes -= 1440
                self.time.day = (self.time.day + 1) % 7
                self.fede.needs.meals_today = 0.0
                self.fede.needs.sleep_today_hours = 0.0
                self._auto_ludopatici_superenalotto()
                self.time.last_forced_event_at_game_min = self.time.minutes
                self.tv_cooking_show_today_shown = False

                if self.news_system:
                    self.news_system.generate_daily_news(self.time.day)

                self.time.month_day += 1
                if self.time.month_day > 30:
                    self.time.month_day = 1
                    rent_amount = float(self.rent.affitto)
                    if self.bank.spend(rent_amount, "Affitto mensile"):
                        self.rent.insoluto = False
                        self.queue_popup(
                            "Banca",
                            [
                                self.fede.voice(
                                    f"Pagato l'affitto di {rent_amount:.0f}€. Provo a fare la brava."
                                )
                            ],
                        )
                    else:
                        self.rent.insoluto = True
                        self.queue_popup(
                            "Avviso",
                            [
                                self.fede.voice(
                                    "Non ho i soldi per l'affitto questo mese. Devo gestire le conseguenze."
                                )
                            ],
                        )

            # Update animations (unchanged)
            self._update_animation(dt)
            self._update_dialogue_fade(dt)
            self._update_tooltip(dt)

            # NEW: Collect Intent from registered systems
            system_intents = self.systems_registry.update_all(self, dt_game_minutes)

            # NEW: Apply all Intent via router
            if system_intents:
                self.intent_router.apply_batch(system_intents)

            # Check hourly stats-gated events
            self._check_stats_gated_events()

            # Check proximity-based context dialogues
            self._check_proximity_dialogues()

            # Social ecosystem update (traits/archetypes/convivenza)
            inhabitants = {self.fede.name: self.fede}
            for roommate in self.roommates:
                inhabitants.setdefault(roommate.name, roommate)

            house_state = {
                "num_people": len(inhabitants),
                "num_rooms": max(1, len(self.roommates) + 1),
                "delta_minutes": max(1, int(dt_game_minutes)),
            }

            self.social_system.update(inhabitants, house_state)
            self.dialogue_system.update_cooldowns(delta_ticks=1)

            # OLD CALLS STILL HERE FOR NOW (will be removed when systems fully migrate)
            # ✅ REMOVED: self.update_weather() - Now handled by WeatherSystem Intent (Phase 7B)
            # ✅ REMOVED: self.update_window_dirt() - Now handled by HouseSystem Intent (Phase 7C)
            # ✅ REMOVED: self.update_house() - Now handled by HouseSystem Intent (Phase 7C)
            # ✅ REMOVED: self.needs_system.update_needs() - Now handled by NeedsSystem Intent (Phase 7D)
            # ✅ REMOVED: self.update_cooking() - Now handled by CookingSystem Intent (Phase 7E)
            # ✅ REMOVED: self.health_system.update_diseases() - Now handled by HealthSystem Intent (Phase 7F)
            # ✅ REMOVED: self.npc_system.update() - Now handled by NPCSystem Intent (Phase 7G)
            # ✅ REMOVED: Extended events timer - Now handled by _check_stats_gated_events() (hourly)

            # Timers (unchanged)
            if self.blackout_timer > 0:
                self.blackout_timer = max(0.0, self.blackout_timer - dt)

            # House + delivery (unchanged for now)
            # ✅ REMOVED: self.update_house() - Migrated above
            # ✅ REMOVED: self.delivery_system.update_delivery() - Now handled by DeliverySystem Intent (Phase 7H)
            # ✅ SKIPPED: self.update_lottery() - LotterySystem handled externally (Phase 7I)
            # ✅ SKIPPED: self.update_affari_tuoi() - AffariTuoiSystem effects passive (Phase 7K)

            # Popups (unchanged)
            self.pump_popups()

            # Event cooldown (unchanged)
            if self.event_cooldown > 0:
                self.event_cooldown = max(0.0, self.event_cooldown - dt)

            # TV Cooking Show (unchanged)
            self._check_tv_cooking_show()

            # Event system (unchanged for now)
            if (
                (not self.dialogue.open)
                and self.event_cooldown <= 0
                and self._should_fire_forced_event()
            ):
                self._mark_forced_event_fired()
                self._fire_event()

            self.next_event_check -= dt
            if self.next_event_check <= 0:
                self.next_event_check = random.uniform(
                    EVENT_CHECK_MIN_REAL_SECONDS, EVENT_CHECK_MAX_REAL_SECONDS
                )
                if (not self.dialogue.open) and self.event_cooldown <= 0:
                    p = (
                        EVENT_BASE_PROB_NIGHT
                        if is_night(self.time.minutes)
                        else EVENT_BASE_PROB_DAY
                    )
                    st = self.house.table_state()
                    if st == "CRUST":
                        p += 0.08
                    elif st == "DIRTY":
                        p += 0.04
                    if random.random() < p:
                        self._fire_event()

            # Input handling (unchanged - will be refactored to PhoneController later)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self._save_persistent()
                    pygame.quit()
                    sys.exit()

                if e.type == pygame.KEYDOWN:
                    if self.lottery_input_mode and self.dialogue.open and e.key == pygame.K_ESCAPE:
                        self.lottery_input_mode = False
                        self.lottery.numbers = []
                        self.lottery_current_selection = 0
                        self.lottery_input_buffer = ""
                        self.lottery_handler.lottery_menu()
                        continue

                    if self.dieci_input_mode and self.dialogue.open and e.key == pygame.K_ESCAPE:
                        self.dieci_input_mode = False
                        self.dieci_numbers = []
                        self.dieci_current_selection = 0
                        self.dieci_input_buffer = ""
                        self.lottery_handler.dieci_menu()
                        continue

                    if e.key == pygame.K_ESCAPE:
                        if self.dialogue.open:
                            self.dialogue.close()
                            self.lottery_input_mode = False
                            self.lottery_input_buffer = ""
                        else:
                            self.paused = not self.paused

                    # Lottery input handling (unchanged)
                    if self.lottery_input_mode and self.dialogue.open:
                        if e.key >= pygame.K_0 and e.key <= pygame.K_9:
                            digit = chr(e.key)
                            new_number = self.lottery_input_buffer + digit
                            if len(new_number) > 2:
                                continue
                            num_val = int(new_number)
                            if num_val >= 1 and num_val <= 90:
                                self.lottery_input_buffer = new_number
                                self.lottery_handler.lottery_select_next_number()
                        elif e.key == pygame.K_BACKSPACE:
                            if self.lottery_input_buffer:
                                self.lottery_input_buffer = self.lottery_input_buffer[:-1]
                                self.lottery_handler.lottery_select_next_number()
                        elif e.key == pygame.K_RETURN:
                            if self.lottery_input_buffer:
                                num_val = int(self.lottery_input_buffer)
                                if num_val >= 1 and num_val <= 90:
                                    if num_val not in self.lottery.numbers:
                                        self.lottery.numbers.append(num_val)
                                        self.lottery_input_buffer = ""
                                        self.lottery_current_selection += 1
                                        self.lottery_handler.lottery_select_next_number()
                                    else:
                                        msg = f"Il {num_val} l'hai già messo."
                                        self.queue_popup("Lotteria", [self.fede.voice(msg)])
                                        self.lottery_input_buffer = ""
                                        self.lottery_handler.lottery_select_next_number()
                                else:
                                    msg = "Da 1 a 90. Non è complicato."
                                    self.queue_popup("Lotteria", [self.fede.voice(msg)])
                                    self.lottery_input_buffer = ""
                                    self.lottery_handler.lottery_select_next_number()
                        continue

                    if self.dieci_input_mode and self.dialogue.open:
                        if e.key >= pygame.K_0 and e.key <= pygame.K_9:
                            digit = chr(e.key)
                            new_number = self.dieci_input_buffer + digit
                            if len(new_number) > 2:
                                continue
                            num_val = int(new_number)
                            if 1 <= num_val <= 90:
                                self.dieci_input_buffer = new_number
                                self.lottery_handler.dieci_select_next_number()
                        elif e.key == pygame.K_BACKSPACE:
                            if self.dieci_input_buffer:
                                self.dieci_input_buffer = self.dieci_input_buffer[:-1]
                                self.lottery_handler.dieci_select_next_number()
                        elif e.key == pygame.K_RETURN:
                            if self.dieci_input_buffer:
                                num_val = int(self.dieci_input_buffer)
                                if 1 <= num_val <= 90:
                                    if num_val not in self.dieci_numbers:
                                        self.dieci_numbers.append(num_val)
                                        self.dieci_input_buffer = ""
                                        self.dieci_current_selection += 1
                                        self.lottery_handler.dieci_select_next_number()
                                    else:
                                        msg = f"Il {num_val} l'hai già messo."
                                        self.queue_popup("Dieci e Lotto", [self.fede.voice(msg)])
                                        self.dieci_input_buffer = ""
                                        self.lottery_handler.dieci_select_next_number()
                                else:
                                    msg = "Da 1 a 90. Non è complicato."
                                    self.queue_popup("Dieci e Lotto", [self.fede.voice(msg)])
                                    self.dieci_input_buffer = ""
                                    self.lottery_handler.dieci_select_next_number()
                        continue

                    if self.dialogue.open:
                        if self.dialogue.choices:
                            if e.key == pygame.K_UP:
                                self.dialogue.sel = (self.dialogue.sel - 1) % len(
                                    self.dialogue.choices
                                )
                            elif e.key == pygame.K_DOWN:
                                self.dialogue.sel = (self.dialogue.sel + 1) % len(
                                    self.dialogue.choices
                                )
                            elif e.key in (pygame.K_RETURN, pygame.K_e):
                                ch = self.dialogue.choices[self.dialogue.sel]
                                if ch.disabled:
                                    self.queue_popup(
                                        "Federica", [self.fede.voice(ch.reason or "Non posso.")]
                                    )
                                else:
                                    self._resolve_action(ch.action, ch.data)
                        continue

                    # Phone (TAB / P)
                    if e.key in (pygame.K_TAB, pygame.K_p):
                        self.audio_manager.play("menu_open")
                        self.open_phone()

                    # Inventory (I)
                    if e.key == pygame.K_i:
                        self.open_inventory()

                    # Stats (S)
                    if e.key == pygame.K_s:
                        self.show_stats_popup()

                    # Quick save (1-3)
                    if e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                        slot = e.key - pygame.K_1
                        self._save_game(slot)
                        self.audio_manager.play("save_game")
                        self.queue_popup(
                            "Salvataggio",
                            [
                                self.fede.voice(
                                    f"Salvato nello slot {slot + 1}. Ora posso respirare."
                                )
                            ],
                        )

                    # Interact
                    if e.key == pygame.K_e:
                        candidates = self._nearby_candidates(max_dist=200)
                        if not candidates:
                            continue
                        if len(candidates) == 1:
                            c = candidates[0]
                            if c["type"] == "item":
                                self._take_item(c["item"])
                            else:
                                self.interact(c["id"])
                        else:
                            self.open_context_menu(candidates)

            # Movement (unchanged)
            if not self.dialogue.open:
                k = pygame.key.get_pressed()
                dx, dy = 0, 0
                if k[pygame.K_RIGHT] or k[pygame.K_d]:
                    dx += self.speed
                if k[pygame.K_LEFT] or k[pygame.K_a]:
                    dx -= self.speed
                if k[pygame.K_DOWN] or k[pygame.K_s]:
                    dy += self.speed
                if k[pygame.K_UP] or k[pygame.K_w]:
                    dy -= self.speed

                if dx != 0 or dy != 0:
                    if abs(dy) >= abs(dx):
                        self.fede.facing = "back" if dy < 0 else "front"
                    else:
                        self.fede.facing = "left" if dx < 0 else "right"
                    self.fede.set_animation("walking")
                else:
                    self.fede.set_animation("idle")

                if dx != 0 and dy != 0:
                    factor = 0.70710678
                    dx = int(dx * factor)
                    dy = int(dy * factor)

                self._try_move(dx, dy)

            # Render (unchanged)
            self._render()

    def run(self) -> None:
        """Main game loop: event handling, update logic, rendering.

        Handles pause menu, day transitions, needs updates, weather,
        cooking, diseases, and all game systems.
        """
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.real_elapsed += dt

            # Skip update if paused
            if self.paused:
                # Still handle input and render even when paused
                for e in pygame.event.get():
                    if e.type == pygame.QUIT:
                        self._save_persistent()
                        return
                        sys.exit()
                    if e.type == pygame.KEYDOWN:
                        if e.key == pygame.K_ESCAPE:
                            self.paused = False
                        elif e.key == pygame.K_UP:
                            self.pause_sel = max(0, self.pause_sel - 1)
                        elif e.key == pygame.K_DOWN:
                            self.pause_sel = min(
                                3, self.pause_sel + 1
                            )  # 4 opzioni: Riprendi, Relazioni, Statistiche, Esci
                        elif e.key == pygame.K_RETURN:
                            if self.pause_sel == 0:
                                self.paused = False
                            elif self.pause_sel == 1:
                                self._show_relationships_menu()
                            elif self.pause_sel == 2:
                                self._show_stats_menu()
                            elif self.pause_sel == 3:
                                self._save_persistent()
                                self.running = False
                                return
                self._render()
                continue

            dt_game_minutes = dt * GAME_MINUTES_PER_REAL_SECOND
            self.time.minutes += dt_game_minutes

            if self.time.minutes >= 1440:
                self.time.minutes -= 1440
                self.time.day = (self.time.day + 1) % 7
                self.fede.needs.meals_today = 0.0
                self.fede.needs.sleep_today_hours = 0.0
                self.time.last_forced_event_at_game_min = self.time.minutes
                self.tv_cooking_show_today_shown = False  # Reset flag per il nuovo giorno

                # Ludopatici L4: schedine giornaliere
                self._auto_ludopatici_superenalotto()

                # Genera notizie per il nuovo giorno
                if self.news_system:
                    self.news_system.generate_daily_news(self.time.day)

                # Avanza il giorno del mese e gestisci l'affitto ogni 30 giorni
                self.time.month_day += 1
                if self.time.month_day > 30:
                    self.time.month_day = 1
                    # Prova ad addebitare l'affitto mensile
                    rent_amount = float(self.rent.affitto)
                    if self.bank.spend(rent_amount, "Affitto mensile"):
                        self.rent.insoluto = False
                        self.queue_popup(
                            "Banca",
                            [
                                self.fede.voice(
                                    f"Pagato l'affitto di {rent_amount:.0f}€. Provo a fare la brava."
                                )
                            ],
                        )
                    else:
                        self.rent.insoluto = True
                        self.queue_popup(
                            "Avviso",
                            [
                                self.fede.voice(
                                    "Non ho i soldi per l'affitto questo mese. Devo gestire le conseguenze."
                                )
                            ],
                        )

            # Update animazioni
            self._update_animation(dt)
            self._update_dialogue_fade(dt)
            self._update_tooltip(dt)

            self.update_window_dirt(dt_game_minutes)
            self.update_cooking(dt)
            self.needs_system.update_needs(dt_game_minutes)
            self.health_system.update(self, dt_game_minutes)

            # Update NPC movements
            self.npc_system.update(self, dt)

            # Check proximity to NPCs for social interaction
            self.nearby_npc = None
            if hasattr(self, "npc_system") and self.npc_system.npc_states:
                closest_distance = float("inf")
                closest_npc = None
                for npc_state in self.npc_system.npc_states:
                    distance = (
                        (self.fede.body.centerx - npc_state.x) ** 2
                        + (self.fede.body.centery - npc_state.y) ** 2
                    ) ** 0.5
                    # Aumentata distanza a 120px per facilitare interazione
                    if distance < 120 and distance < closest_distance:
                        closest_distance = distance
                        closest_npc = npc_state.character.name
                if closest_npc:
                    self.nearby_npc = closest_npc

            # Update social menu animation
            if hasattr(self, "social_menu"):
                self.social_menu.update(dt)

            # Timers
            if self.blackout_timer > 0:
                self.blackout_timer = max(0.0, self.blackout_timer - dt)

            # House + delivery
            self.update_house(dt)
            self.delivery_system.update_delivery(dt)
            self.update_lottery()
            self.update_affari_tuoi(dt)

            # Popups
            self.pump_popups()

            # Event cooldown
            if self.event_cooldown > 0:
                self.event_cooldown = max(0.0, self.event_cooldown - dt)

            # TV Cooking Show (11:00-12:00) - Daily
            self._check_tv_cooking_show()

            # Forced event every 5 game hours
            if (
                (not self.dialogue.open)
                and self.event_cooldown <= 0
                and self._should_fire_forced_event()
            ):
                self._mark_forced_event_fired()
                self._fire_event()

            # Random event checks 30–60s real
            self.next_event_check -= dt
            if self.next_event_check <= 0:
                self.next_event_check = random.uniform(
                    EVENT_CHECK_MIN_REAL_SECONDS, EVENT_CHECK_MAX_REAL_SECONDS
                )
                if (not self.dialogue.open) and self.event_cooldown <= 0:
                    p = (
                        EVENT_BASE_PROB_NIGHT
                        if is_night(self.time.minutes)
                        else EVENT_BASE_PROB_DAY
                    )
                    st = self.house.table_state()
                    if st == "CRUST":
                        p += 0.08
                    elif st == "DIRTY":
                        p += 0.04
                    if random.random() < p:
                        self._fire_event()

            # INPUT
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self._save_persistent()
                    pygame.quit()
                    sys.exit()

                # Social menu input handling (priorità alta)
                if hasattr(self, "social_menu") and self.social_menu.is_open:
                    selected_action = self.social_menu.handle_input(e)
                    if selected_action:
                        # Esegui azione sociale selezionata
                        self._execute_social_action(selected_action)
                    continue  # Consuma l'input se menu aperto

                if e.type == pygame.KEYDOWN:
                    # Gestione input numerico per la lotteria (nuovo sistema sequenziale)
                    # DEVE essere controllato PRIMA del generico ESC
                    if self.lottery_input_mode and self.dialogue.open and e.key == pygame.K_ESCAPE:
                        # Annulla la lotteria
                        self.lottery_input_mode = False
                        self.lottery.numbers = []
                        self.lottery_current_selection = 0
                        self.lottery_input_buffer = ""
                        self.lottery_handler.lottery_menu()
                        continue

                    if self.dieci_input_mode and self.dialogue.open and e.key == pygame.K_ESCAPE:
                        self.dieci_input_mode = False
                        self.dieci_numbers = []
                        self.dieci_current_selection = 0
                        self.dieci_input_buffer = ""
                        self.lottery_handler.dieci_menu()
                        continue

                    if e.key == pygame.K_ESCAPE:
                        if self.dialogue.open:
                            self.dialogue.close()
                            self.lottery_input_mode = False
                            self.lottery_input_buffer = ""
                        else:
                            self.paused = not self.paused

                    # Gestione input numerico per la lotteria
                    if self.lottery_input_mode and self.dialogue.open:
                        if e.key >= pygame.K_0 and e.key <= pygame.K_9:
                            digit = chr(e.key)
                            new_number = self.lottery_input_buffer + digit

                            # Previeni input troppo lungo (massimo 2 cifre)
                            if len(new_number) > 2:
                                continue

                            num_val = int(new_number)
                            # Accetta solo numeri validi (1-90)
                            if num_val >= 1 and num_val <= 90:
                                self.lottery_input_buffer = new_number
                                # Ri-visualizza il menu
                                self.lottery_handler.lottery_select_next_number()
                            # Se supera 90, ignora silenziosamente

                        elif e.key == pygame.K_BACKSPACE:
                            if self.lottery_input_buffer:
                                self.lottery_input_buffer = self.lottery_input_buffer[:-1]
                                # Ri-visualizza il menu
                                self.lottery_handler.lottery_select_next_number()

                        elif e.key == pygame.K_RETURN:
                            # Conferma il numero digitato
                            if self.lottery_input_buffer:
                                num_val = int(self.lottery_input_buffer)
                                if num_val >= 1 and num_val <= 90:
                                    if num_val not in self.lottery.numbers:
                                        self.lottery.numbers.append(num_val)
                                        self.lottery_input_buffer = ""
                                        self.lottery_current_selection += 1
                                        self.lottery_handler.lottery_select_next_number()
                                    else:
                                        # Numero già scelto
                                        msg = f"Il {num_val} l'hai già messo."
                                        self.queue_popup("Lotteria", [self.fede.voice(msg)])
                                        self.lottery_input_buffer = ""
                                        self.lottery_handler.lottery_select_next_number()
                                else:
                                    # Numero fuori range
                                    msg = "Da 1 a 90. Non è complicato."
                                    self.queue_popup("Lotteria", [self.fede.voice(msg)])
                                    self.lottery_input_buffer = ""
                                    self.lottery_handler.lottery_select_next_number()
                        # Continua a bloccare altri input quando in modalità lotteria

                    # Gestione input numerico per Dieci e Lotto
                    if self.dieci_input_mode and self.dialogue.open:
                        if e.key >= pygame.K_0 and e.key <= pygame.K_9:
                            digit = chr(e.key)
                            new_number = self.dieci_input_buffer + digit

                            if len(new_number) > 2:
                                continue

                            num_val = int(new_number)
                            if 1 <= num_val <= 90:
                                self.dieci_input_buffer = new_number
                                self.lottery_handler.dieci_select_next_number()

                        elif e.key == pygame.K_BACKSPACE:
                            if self.dieci_input_buffer:
                                self.dieci_input_buffer = self.dieci_input_buffer[:-1]
                                self.lottery_handler.dieci_select_next_number()

                        elif e.key == pygame.K_RETURN:
                            if self.dieci_input_buffer:
                                num_val = int(self.dieci_input_buffer)
                                if 1 <= num_val <= 90:
                                    if num_val not in self.dieci_numbers:
                                        self.dieci_numbers.append(num_val)
                                        self.dieci_input_buffer = ""
                                        self.dieci_current_selection += 1
                                        self.lottery_handler.dieci_select_next_number()
                                    else:
                                        msg = f"Il {num_val} l'hai già messo."
                                        self.queue_popup("Dieci e Lotto", [self.fede.voice(msg)])
                                        self.dieci_input_buffer = ""
                                        self.lottery_handler.dieci_select_next_number()
                                else:
                                    msg = "Da 1 a 90. Non è complicato."
                                    self.queue_popup("Dieci e Lotto", [self.fede.voice(msg)])
                                    self.dieci_input_buffer = ""
                                    self.lottery_handler.dieci_select_next_number()
                        continue

                    if self.dialogue.open:
                        if self.dialogue.choices:
                            if e.key == pygame.K_UP:
                                self.dialogue.sel = (self.dialogue.sel - 1) % len(
                                    self.dialogue.choices
                                )
                            elif e.key == pygame.K_DOWN:
                                self.dialogue.sel = (self.dialogue.sel + 1) % len(
                                    self.dialogue.choices
                                )
                            elif e.key in (pygame.K_RETURN, pygame.K_e):
                                ch = self.dialogue.choices[self.dialogue.sel]
                                if ch.disabled:
                                    self.queue_popup(
                                        "Federica",
                                        [self.fede.voice(ch.reason or "Non posso.")],
                                    )
                                else:
                                    self._resolve_action(ch.action, ch.data)
                        continue

                    # Phone (TAB / P)
                    if e.key in (pygame.K_TAB, pygame.K_p):
                        self.audio_manager.play("menu_open")
                        self.open_phone()

                    # Inventory (I)
                    if e.key == pygame.K_i:
                        self.open_inventory()

                    # Stats (S)
                    if e.key == pygame.K_s:
                        self.show_stats_popup()

                    # Quick save slots (1-3)
                    if e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                        slot = e.key - pygame.K_1  # 0, 1, or 2
                        self._save_game(slot)
                        self.audio_manager.play("save_game")
                        self.queue_popup(
                            "Salvataggio",
                            [
                                self.fede.voice(
                                    f"Salvato nello slot {slot + 1}. Ora posso respirare."
                                )
                            ],
                        )

                    # Interact
                    if e.key == pygame.K_e:
                        # Check if near NPC for social interaction
                        if hasattr(self, "nearby_npc") and self.nearby_npc:
                            # Non aprire se già aperto
                            if not self.social_menu.is_open:
                                self._open_social_menu(self.nearby_npc)
                            continue

                        candidates = self._nearby_candidates(max_dist=200)
                        if not candidates:
                            # nothing nearby
                            continue

                        if len(candidates) == 1:
                            c = candidates[0]
                            if c["type"] == "item":
                                self._take_item(c["item"])
                            else:
                                self.interact(c["id"])
                        else:
                            # Apri menu contestuale con tutte le opzioni
                            self.open_context_menu(candidates)

            # Movement (WASD + arrows) + facing update
            if not self.dialogue.open:
                k = pygame.key.get_pressed()
                dx = 0
                dy = 0

                if k[pygame.K_RIGHT] or k[pygame.K_d]:
                    dx += self.speed
                if k[pygame.K_LEFT] or k[pygame.K_a]:
                    dx -= self.speed
                if k[pygame.K_DOWN] or k[pygame.K_s]:
                    dy += self.speed
                if k[pygame.K_UP] or k[pygame.K_w]:
                    dy -= self.speed

                if dx != 0 or dy != 0:
                    if abs(dy) >= abs(dx):
                        self.fede.facing = "back" if dy < 0 else "front"
                    else:
                        self.fede.facing = "left" if dx < 0 else "right"
                    self.fede.set_animation("walking")
                else:
                    self.fede.set_animation("idle")

                # Normalize diagonal speed to avoid faster diagonal movement
                if dx != 0 and dy != 0:
                    factor = 0.70710678
                    dx = int(dx * factor)
                    dy = int(dy * factor)

                self._try_move(dx, dy)

            # Render
            self._render()

    def play_lottery(self):
        cost = 5.0

        if not self.bank.spend(cost, "Gratta e vinci"):
            self.say_fede("Non ho nemmeno cinque euro.")
            return

        roll = random.random()

        if roll < 0.02:
            self.bank.earn(500.0, "Vincita")
            self.say(
                "Smartphone",
                [self.fede.voice("Cinque euro. Cinquecento indietro. Milano ogni tanto sbaglia")],
            )
        elif roll < 0.10:
            self.bank.earn(50.0, "Vincita")
            self.say(
                "Smartphone",
                [self.fede.voice("Cinquanta. Non cambia niente. Però respira")],
            )
        else:
            self.say("Smartphone", [self.fede.voice("Niente. Come previsto")])

        self.lottery.cooldown_days = 7

    # -----------------------------
    # Render
    # -----------------------------
    def _render(self) -> None:
        """Main rendering method: draws room, objects, character, UI.

        Handles night overlay, blackout effects, object states (table dirt,
        window dirt, etc.), character animation, and all UI elements.
        """
        self.screen.fill(BG)
        pygame.draw.rect(self.screen, ROOM_COL, self.room)

        # NOTE: Night and blackout overlays use alpha blending for atmospheric effects
        # Alpha values configurable via NIGHT_OVERLAY_ALPHA and BLACKOUT_OVERLAY_ALPHA
        if is_night(self.time.minutes):
            overlay = pygame.Surface((self.W, self.H))
            overlay.set_alpha(NIGHT_OVERLAY_ALPHA)  # UI constant
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))

        if self.blackout_timer > 0:
            overlay = pygame.Surface((self.W, self.H))
            overlay.set_alpha(BLACKOUT_OVERLAY_ALPHA)  # UI constant
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))

        for o in self.objects:
            if o["id"] == "tavolo":
                st = self.house.table_state()
                col = (
                    TABLE_CLEAN
                    if st == "CLEAN"
                    else (TABLE_DIRTY if st == "DIRTY" else TABLE_CRUST)
                )
            elif o["id"] == "gabinetto":
                col = WC_COL
            elif o["id"] == "doccia":
                col = SHOWER_COL
            elif o["id"] == "tv":
                col = (50, 50, 80)  # Blu TV
            elif o["id"] == "finestra":
                d = self.window.dirt
                col = (
                    int(WINDOW_COL[0] * (1.0 - 0.25 * d)),
                    int(WINDOW_COL[1] * (1.0 - 0.25 * d)),
                    int(WINDOW_COL[2] * (1.0 - 0.25 * d)),
                )
            elif o["id"] == "porta":
                col = DOOR_COL
            else:
                col = OBJ_SOLID if o["solid"] else OBJ_PASS

            pygame.draw.rect(self.screen, col, o["rect"])
            self.screen.blit(
                self.font.render(o["id"], True, (210, 210, 215)),
                (o["rect"].x + 6, o["rect"].y + 6),
            )

        # Highlight hovered object or item
        hovered = self._hovered_object()
        if hovered:
                try:
                    hr = (
                        hovered.get("rect")
                        if isinstance(hovered, dict) and hovered.get("rect")
                        else hovered["rect"]
                    )
                    outline = pygame.Rect(hr.x - 4, hr.y - 4, hr.w + 8, hr.h + 8)
                    pygame.draw.rect(self.screen, (255, 200, 80), outline, 2)
                except Exception as e:
                    logger.exception("Rendering hovered outline failed for %s: %s", hovered, e, exc_info=True)

        # Render world items (oggetti sul tavolo)
        for item in self.world_items:
            if not item.in_inventory and item.world_pos:
                # Colore diverso per tipo di oggetto
                if item.item_type == "wallet":
                    col = (200, 150, 80)  # Marrone portafoglio
                else:  # keys
                    col = (200, 200, 100)  # Giallo-oro chiavi

                pygame.draw.rect(self.screen, col, item.world_pos)
                pygame.draw.rect(self.screen, (250, 250, 250), item.world_pos, 1)  # Border
                label = "💰" if item.item_type == "wallet" else "🔑"
                self.screen.blit(
                    self.font.render(label, True, (50, 50, 50)),
                    (item.world_pos.x + 8, item.world_pos.y + 2),
                )

        # Render roommates con sprite animate (invece di cerchi)
        self.npc_system.render(self.screen)

        # DEBUG: Mostra cerchio di interazione quando vicino a NPC
        if hasattr(self, "nearby_npc") and self.nearby_npc and not self.paused:
            pygame.draw.circle(
                self.screen,
                (100, 255, 100),
                (self.fede.body.centerx, self.fede.body.centery),
                120,
                2,
            )

        key = f"federica_{self.fede.facing}"
        # Applica il bobbing verticale
        sprite_pos = self.fede.body.topleft
        sprite_pos_with_bob = (sprite_pos[0], sprite_pos[1] + self.fede.bob_offset)
        self.screen.blit(self.assets[key], sprite_pos_with_bob)

        dayname = DAYS[self.time.day]
        t = fmt_time(self.time.minutes)

        fame = (
            int(self.fede.needs.meals_today / DAILY_MEALS_REQUIRED * 100)
            if DAILY_MEALS_REQUIRED
            else 0
        )
        sonno = (
            int(self.fede.needs.sleep_today_hours / DAILY_SLEEP_REQUIRED_HOURS * 100)
            if DAILY_SLEEP_REQUIRED_HOURS
            else 0
        )
        fru = self.fede.needs.frustrazione
        mood = self.fede.mood_tag()

        hygiene = int(self.fede.needs.hygiene_level() * 100)
        bagno = int(self.fede.needs.bathroom_level() * 100)

        # Mostra livello e protagonista
        level_info = f"LIVELLO {self.selected_level}/10: {self.current_level.location_name} | {self.fede.name} ({self.fede.job})"
        self.screen.blit(
            self.font.render(level_info, True, (150, 200, 250)),
            (self.room.x, self.room.y - 44),
        )

        self.screen.blit(
            self.font.render(f"{dayname} {t}", True, TEXT),
            (self.room.x, self.room.y - 26),
        )
        self.screen.blit(
            self.font.render(
                f"Fame: {fame}%  Sonno: {sonno}%  Igiene: {hygiene}%  Bagno: {bagno}%  Frustrazione: {fru:.2f}",
                True,
                TEXT,
            ),
            (self.room.x, self.room.y - 8),
        )

        st = self.house.table_state()
        table_label = (
            "Tavolo: pulito"
            if st == "CLEAN"
            else ("Tavolo: sporco" if st == "DIRTY" else "Tavolo: incrostato")
        )
        self.screen.blit(
            self.font.render(table_label, True, MUTED), (self.room.x, self.room.y + 12)
        )

        # Mostra inventario se ha oggetti
        if self.fede.inventory:
            inv_text = "Inventario: " + ", ".join(i.name for i in self.fede.inventory)
            self.screen.blit(
                self.font.render(inv_text, True, (150, 200, 150)),
                (self.room.x, self.room.y + 30),
            )

        if self.delivery.active and (not self.delivery.picked_up) and (not self.delivery.lost):
            if self.delivery.arrived:
                msg = f"Delivery: {self.delivery.food} (sotto)"
            else:
                remaining = max(
                    0.0,
                    (self.delivery.ordered_at_real + self.delivery.eta_real) - self.real_elapsed,
                )
                msg = f"Delivery: {self.delivery.food} ({remaining:.0f}s)"
            self.screen.blit(self.font.render(msg, True, TEXT), (self.room.x, self.room.y + 32))

        # Mostra i coinquilini nel HUD inferiore sinistro
        if self.roommates:
            roommates_names = ", ".join(r.name for r in self.roommates)
            roommates_info = f"In casa: {roommates_names}"
            self.screen.blit(
                self.font.render(roommates_info, True, (180, 150, 200)),
                (self.room.x, self.room.y + 50),
            )

        # Render Social UI (Convivenza, Archetype, Factions) - PHASE 7
        if hasattr(self, "social_ui") and hasattr(self, "social_system"):
            from models.archetypes import compute_archetype

            # Milano is already a dict in Character dataclass
            archetype_name = compute_archetype(self.fede.traits, self.fede.milano)
            self.social_ui.render_compact_social_hud(
                screen=self.screen,
                social_system=self.social_system,
                player_name=self.fede.name,
                archetype_name=archetype_name,
                x=self.W - 320,
                y=20,
                max_width=300,
            )

        if not self.dialogue.open and not self.paused:
            self.screen.blit(
                self.font.render("Move: WASD/Frecce  Interact: E  Phone: TAB/P", True, MUTED),
                (self.room.x, self.room.bottom + 8),
            )

            # Mostra prompt interazione NPC
            if hasattr(self, "nearby_npc") and self.nearby_npc and not self.social_menu.is_open:
                prompt_text = f"💬 Premi E per parlare con {self.nearby_npc}"
                prompt_surface = self.font.render(prompt_text, True, (150, 255, 150))
                prompt_rect = prompt_surface.get_rect(center=(self.W // 2, self.H - 100))
                # Background
                bg_rect = pygame.Rect(
                    prompt_rect.x - 10,
                    prompt_rect.y - 5,
                    prompt_rect.width + 20,
                    prompt_rect.height + 10,
                )
                bg_surface = pygame.Surface((bg_rect.width, bg_rect.height))
                bg_surface.fill((30, 30, 35))
                bg_surface.set_alpha(200)
                self.screen.blit(bg_surface, bg_rect)
                pygame.draw.rect(self.screen, (100, 200, 100), bg_rect, 2)
                self.screen.blit(prompt_surface, prompt_rect)

        # Render Social Menu (overlay)
        if hasattr(self, "social_menu"):
            self.social_menu.render(self.screen, self.W, self.H)

        # Pause overlay
        if self.paused:
            overlay = pygame.Surface((self.W, self.H))
            overlay.set_alpha(100)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))

            pause_text = self.big.render("PAUSA", True, (255, 255, 255))
            pause_rect = pause_text.get_rect(center=(self.W // 2, self.H // 2 - 120))
            self.screen.blit(pause_text, pause_rect)

            # Meteo
            info_text = self.font.render(f"Meteo: {self.weather.kind}", True, (200, 200, 200))
            info_rect = info_text.get_rect(center=(self.W // 2, self.H // 2 - 40))
            self.screen.blit(info_text, info_rect)

            # Menu di pausa
            options = ["Riprendi", "Relazioni", "Statistiche", "Esci dal gioco"]
            for i, opt in enumerate(options):
                color = (255, 255, 100) if i == self.pause_sel else (200, 200, 200)
                opt_text = self.font.render(opt, True, color)
                opt_rect = opt_text.get_rect(center=(self.W // 2, self.H // 2 + 40 + i * 40))
                self.screen.blit(opt_text, opt_rect)

        if self.dialogue.open:
            # Calcola altezza necessaria per le scelte
            num_choices = len(self.dialogue.choices)
            choices_height = num_choices * 24 + 20  # 24px per linea + padding
            lines_height = len(self.dialogue.lines) * 24 + 50  # Linee + titolo + padding
            min_box_height = lines_height + choices_height + 20
            box_height = max(240, min(min_box_height, self.H - 80))  # Min 240, max schermo-80

            box = pygame.Rect(20, self.H - box_height, self.W - 40, box_height)

            # Create surface for dialogue box with alpha blending
            dialogue_surface = pygame.Surface((self.W - 40, box_height))
            dialogue_surface.fill(PANEL)
            dialogue_surface.set_alpha(self.dialogue.alpha)
            self.screen.blit(dialogue_surface, (20, self.H - box_height))

            # Draw border without alpha (stays visible)
            pygame.draw.rect(self.screen, (220, 220, 225), box, 2)

            # Draw title with current alpha
            title_text = self.big.render(self.dialogue.title, True, TEXT)
            title_text.set_alpha(self.dialogue.alpha)
            self.screen.blit(
                title_text,
                (box.x + 16, box.y + 14),
            )

            # Draw dialogue lines with alpha
            for i, line in enumerate(self.dialogue.lines):
                line_text = self.font.render(line, True, TEXT)
                line_text.set_alpha(self.dialogue.alpha)
                self.screen.blit(
                    line_text,
                    (box.x + 16, box.y + 56 + i * 24),
                )

            # Draw choices with alpha
            choices_start_y = box.y + 56 + len(self.dialogue.lines) * 24 + 10
            for i, ch in enumerate(self.dialogue.choices):
                choice_y = choices_start_y + i * 24
                # Se la scelta esce dal box, fermati
                if choice_y + 24 > box.y + box_height:
                    break

                selected = i == self.dialogue.sel
                if ch.disabled:
                    col = DIM if not selected else MUTED
                    label = f"{ch.label} [{ch.reason}]" if ch.reason else ch.label
                else:
                    col = (255, 255, 255) if selected else MUTED
                    label = ch.label

                choice_text = self.font.render(label, True, col)
                choice_text.set_alpha(self.dialogue.alpha)
                self.screen.blit(choice_text, (box.x + 16, choice_y))

        # Draw tooltip for hovered object
        if self.tooltip_object_id and self.tooltip_alpha > 0:
            tooltip_text = OBJECT_TOOLTIPS.get(self.tooltip_object_id, "")
            if tooltip_text:
                # Render tooltip text
                tt_surface = self.font.render(tooltip_text, True, (255, 255, 200))
                tt_surface.set_alpha(self.tooltip_alpha)

                # Get mouse position for tooltip placement
                mouse_x, mouse_y = pygame.mouse.get_pos()

                # Create background box for tooltip
                tt_bg = pygame.Surface((tt_surface.get_width() + 12, tt_surface.get_height() + 8))
                tt_bg.fill((40, 40, 40))  # Dark background
                tt_bg.set_alpha(self.tooltip_alpha)

                # Position tooltip near mouse (offset to not cover cursor)
                tt_x = max(0, min(mouse_x + 15, self.W - tt_bg.get_width() - 5))
                tt_y = max(0, min(mouse_y + 15, self.H - tt_bg.get_height() - 5))

                self.screen.blit(tt_bg, (tt_x, tt_y))
                self.screen.blit(tt_surface, (tt_x + 6, tt_y + 4))

        pygame.display.flip()


if __name__ == "__main__":
    # Crea una piccola finestra per il menu di selezione livello
    game = Game()  # Crea con default Livello 3
    selected_level = game.show_level_select_menu()

    # Ricrea il gioco con il livello selezionato
    if selected_level != game.selected_level:
        # Se l'utente ha selezionato un livello diverso, crea una nuova istanza
        game = Game(selected_level=selected_level)

    game.run()
