"""
Stats-Gated Random Events System.

Events that trigger based on M.I.L.A.N.O. stats, traits, and game state.
Consequences affect gameplay mechanics differently based on character stats.

Includes seasonal disease triggering system.
"""

import random
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from main import Game


class EventCategory(Enum):
    """Types of random events."""

    SOCIAL = "social"
    HEALTH = "health"
    ECONOMIC = "economic"
    ENVIRONMENTAL = "environmental"
    DISCOVERY = "discovery"


@dataclass
class EventOutcome:
    """Possible outcome of an event."""

    name: str
    description: str

    # Stat changes
    # {"fame": -10, "sonno": -5}
    stat_changes: dict[str, int] = field(default_factory=dict)
    frustration_delta: float = 0.0
    money_delta: float = 0.0

    # Affinity changes with others
    # {"Dr. Rossi": -5.0}
    affinity_changes: dict[str, float] = field(default_factory=dict)

    # Trait changes (temporary or permanent)
    # {"Meticoloso": 0.5} (buff/debuff)
    trait_modifications: dict[str, float] = field(default_factory=dict)


@dataclass
class StatsGatedEvent:
    """Random event that triggers based on conditions."""

    id: str
    category: EventCategory
    name: str
    description: str

    # Trigger conditions
    min_stat: dict[str, int] | None = None  # {"N": 3}
    max_stat: dict[str, int] | None = None

    min_frustration: float = 0.0
    max_frustration: float = 100.0

    min_time_minute: int = 0  # Time of day (0-1440)
    max_time_minute: int = 1440

    required_traits: set[str] | None = None
    forbidden_traits: set[str] | None = None

    # Probability of triggering (0-1)
    trigger_probability: float = 0.1

    # Outcomes (different based on player stats)
    default_outcome: EventOutcome = field(
        default_factory=lambda: EventOutcome(name="Default", description="")
    )
    # {stat_key: outcome}
    outcome_modifiers: dict[str, EventOutcome] = field(default_factory=dict)

    # Side effects
    callback: Callable[["StatsGatedEvent", Any], None] | None = None

    def check_trigger(
        self,
        character_name: str,
        milano: dict[str, int],
        traits: set[str],
        frustration: float,
        current_time_minute: int,
    ) -> bool:
        """Check if event should trigger."""

        # Random probability check
        if random.random() > self.trigger_probability:
            return False

        # Check stats
        if self.min_stat:
            for stat, min_val in self.min_stat.items():
                if milano.get(stat, 1) < min_val:
                    return False

        if self.max_stat:
            for stat, max_val in self.max_stat.items():
                if milano.get(stat, 1) > max_val:
                    return False

        # Check frustration
        if not (self.min_frustration <= frustration <= self.max_frustration):
            return False

        # Check time
        if not (self.min_time_minute <= current_time_minute <= self.max_time_minute):
            return False

        # Check traits
        if self.required_traits:
            if not self.required_traits.issubset(traits):
                return False

        if self.forbidden_traits:
            if self.forbidden_traits & traits:
                return False

        return True

    def get_outcome(self, milano: dict[str, int]) -> EventOutcome:
        """Get appropriate outcome based on character stats."""

        # Check for stat-based outcome modifiers
        for stat_key, outcome in self.outcome_modifiers.items():
            parts = stat_key.split("_")
            if len(parts) == 3 and parts[0] in {"min", "max"}:
                stat_name = parts[1]
                threshold = int(parts[2])
                if parts[0] == "min" and milano.get(stat_name, 1) >= threshold:
                    return outcome
                if parts[0] == "max" and milano.get(stat_name, 10) <= threshold:
                    return outcome

        return self.default_outcome


class StatsGatedEventSystem:
    """Manages random event pool and triggering."""

    def __init__(self):
        """Initialize event system."""
        self.events: dict[str, StatsGatedEvent] = {}
        # Currently active events
        self.active_events: dict[str, StatsGatedEvent] = {}
        # Track who experienced what
        self.event_history: dict[str, list[str]] = {}

    def register_event(self, event: StatsGatedEvent) -> None:
        """Register a new event."""
        self.events[event.id] = event

    def check_events(
        self,
        character_name: str,
        milano: dict[str, int],
        traits: set[str],
        frustration: float,
        current_time_minute: int,
    ) -> StatsGatedEvent | None:
        """
        Check all registered events to see if any should trigger.

        Returns:
            Triggered event, or None.
        """

        triggerable = [
            event
            for event in self.events.values()
            if event.check_trigger(
                character_name,
                milano,
                traits,
                frustration,
                current_time_minute,
            )
        ]

        if triggerable:
            return random.choice(triggerable)

        return None

    def execute_event(
        self,
        event: StatsGatedEvent,
        character_name: str,
        milano: dict[str, int],
        game_state: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Execute event and return consequences.

        Returns:
            Dict with changes to apply (needs, affinity, money, etc.)
        """

        outcome = event.get_outcome(milano)

        changes = {
            "stat_changes": outcome.stat_changes.copy(),
            "frustration_delta": outcome.frustration_delta,
            "money_delta": outcome.money_delta,
            "affinity_changes": outcome.affinity_changes.copy(),
            "event_name": event.name,
            "event_description": event.description,
        }

        # Call callback if exists
        if event.callback:
            event.callback(event, game_state)

        # Record in history
        if character_name not in self.event_history:
            self.event_history[character_name] = []
        self.event_history[character_name].append(event.id)

        return changes

    def update(self, state: object = None, dt: float = 0.0) -> list:
        """Update events system (SystemsRegistry interface). Returns empty intent list.

        This is a minimal compatibility shim so the system can be called by
        the SystemsRegistry. The event system currently does not emit intents
        each tick; events are checked on-demand via `check_events`.
        """
        return []


# === Example Events ===

# HIGH NERBO: Resistance to illness
EVENT_RESILIENCE = StatsGatedEvent(
    id="resilience_001",
    category=EventCategory.HEALTH,
    name="Resistenza Fisica",
    description="La tua forma fisica ti aiuta a evitare l'influenza.",
    min_stat={"N": 7},
    trigger_probability=0.15,
    default_outcome=EventOutcome(
        name="Immunità",
        description="Rimani in forma nonostante il virus in giro.",
        frustration_delta=-5.0,
    ),
)

# LOW INTUITO: Missed opportunities
EVENT_MISSED_LOTTERY = StatsGatedEvent(
    id="missed_lottery_001",
    category=EventCategory.ECONOMIC,
    name="Occasione Persa",
    description=("Non hai notato i numeri vincenti della lotteria questa settimana."),
    max_stat={"I": 2},
    min_time_minute=480,  # Afternoon
    max_time_minute=1200,
    trigger_probability=0.08,
    default_outcome=EventOutcome(
        name="Opportunità Mancata",
        description=("Avresti potuto vincere... se solo avessi pagato attenzione."),
        frustration_delta=3.0,
    ),
)

# HIGH INTUITO: Gambling opportunity
EVENT_INTUITIVE_GAMBLE = StatsGatedEvent(
    id="intuitive_gamble_001",
    category=EventCategory.ECONOMIC,
    name="Istinto Vincente",
    description="Il tuo istinto ti dice quali numeri giocare.",
    min_stat={"I": 7},
    trigger_probability=0.12,
    default_outcome=EventOutcome(
        name="Presentimento",
        description="Ti senti fortunato oggi.",
        money_delta=50.0,
        frustration_delta=-2.0,
    ),
)

# METICULOUS + LOW FRUSTRATION: Cleaning satisfaction
EVENT_CLEANING_SATISFACTION = StatsGatedEvent(
    id="clean_satisfaction_001",
    category=EventCategory.SOCIAL,
    name="Soddisfazione della Pulizia",
    description="La casa è impeccabile.",
    required_traits={"Meticoloso"},
    max_frustration=30.0,
    trigger_probability=0.2,
    default_outcome=EventOutcome(
        name="Ordine Perfetto",
        description="Tutto è al suo posto. Senti una profonda serenità.",
        frustration_delta=-10.0,
    ),
)

# DISORDERLY + HIGH FRUSTRATION: Chaos avalanche
EVENT_CHAOS_AVALANCHE = StatsGatedEvent(
    id="chaos_avalanche_001",
    category=EventCategory.ENVIRONMENTAL,
    name="Valanga di Caos",
    description="La casa diventa sempre più disordinata.",
    required_traits={"Disordinato"},
    min_frustration=60.0,
    trigger_probability=0.15,
    default_outcome=EventOutcome(
        name="Esplode il Disordine",
        description="Non riesci più a trovare niente. La frustrazione sale.",
        frustration_delta=15.0,
        stat_changes={"sonno": -20},
    ),
)

# GOURMET + QUALITY FOOD: Culinary joy
EVENT_CULINARY_JOY = StatsGatedEvent(
    id="culinary_joy_001",
    category=EventCategory.DISCOVERY,
    name="Gioia Culinaria",
    description="Mangi un pasto eccezionale.",
    required_traits={"Gourmet"},
    trigger_probability=0.25,
    default_outcome=EventOutcome(
        name="Estasi Culinaria",
        description="Questo cibo è... una rivelazione.",
        frustration_delta=-15.0,
    ),
)

# LOW MULTITASKING + BUSY SCHEDULE: Burnout
EVENT_BURNOUT = StatsGatedEvent(
    id="burnout_001",
    category=EventCategory.HEALTH,
    name="Esaurimento Nervoso",
    description="Hai troppe cose da fare.",
    max_stat={"M": 3},
    min_frustration=70.0,
    trigger_probability=0.1,
    default_outcome=EventOutcome(
        name="Crollo",
        description="Non riesci a tenere il passo. Devi riposare.",
        frustration_delta=20.0,
        stat_changes={"sonno": -40, "fame": -15},
    ),
)

# HIGH LEADERSHIP + FACTION PRESENT: Mediation success
EVENT_MEDIATION_SUCCESS = StatsGatedEvent(
    id="mediation_success_001",
    category=EventCategory.SOCIAL,
    name="Mediazione Riuscita",
    description="Riesci a calmare una disputa tra coinquilini.",
    min_stat={"L": 6},
    trigger_probability=0.08,
    default_outcome=EventOutcome(
        name="Pace Raggiunta",
        description="La casa è di nuovo armoniosa grazie a te.",
        frustration_delta=-5.0,
        affinity_changes={"generic_npc_1": 3.0, "generic_npc_2": 3.0},
    ),
)

# SOCIAL VAMPIRE: Exhaustion from attention-seeking
EVENT_SOCIAL_DRAIN = StatsGatedEvent(
    id="social_drain_001",
    category=EventCategory.SOCIAL,
    name="Prosciugamento Sociale",
    description="Sei esausto dalle continue richieste di attenzione.",
    required_traits={"Socievole"},
    trigger_probability=0.12,
    default_outcome=EventOutcome(
        name="Isolamento Forzato",
        description="Hai bisogno di stare solo.",
        frustration_delta=8.0,
        stat_changes={"sonno": -10},
    ),
)

# WEAK BLADDER EMERGENCY
EVENT_BATHROOM_EMERGENCY = StatsGatedEvent(
    id="bathroom_emergency_001",
    category=EventCategory.HEALTH,
    name="Emergenza Bagno",
    description="Devi usare il bagno subito!",
    required_traits={"Vescica Debole"},
    min_frustration=40.0,
    trigger_probability=0.2,
    default_outcome=EventOutcome(
        name="Fretta",
        description="Devi correre al bagno.",
        frustration_delta=5.0,
    ),
)


# ============================================================================
# SEASONAL DISEASE SYSTEM
# ============================================================================


def get_season_from_month(month: int) -> str:
    """Get season name from month (1-12).
    
    Args:
        month: Month number (1-12)
        
    Returns:
        Season name: "Inverno", "Primavera", "Estate", "Autunno"
    """
    if month in [12, 1, 2]:
        return "Inverno"
    elif month in [3, 4, 5]:
        return "Primavera"
    elif month in [6, 7, 8]:
        return "Estate"
    else:  # 9, 10, 11
        return "Autunno"


# Seasonal disease pools with probabilities
SEASONAL_DISEASES = {
    "Inverno": [
        ("Influenza", 0.25),
        ("Raffreddore", 0.40),
        ("Bronchite acuta", 0.15),
        ("Mal di gola / faringite", 0.35),
        ("Dolori articolari da freddo", 0.30),
        ("Spossatezza invernale", 0.20),
    ],
    "Primavera": [
        ("Rinite allergica", 0.25),
        ("Congiuntivite allergica", 0.15),
        ("Mal di testa da sbalzi primaverili", 0.30),
        ("Stanchezza primaverile", 0.25),
        ("Virus respiratori autunnali", 0.20),
        ("Astenia primaverile", 0.20),
    ],
    "Estate": [
        ("Colpo di calore", 0.10),
        ("Scottature solari", 0.35),
        ("Punture di insetti", 0.45),
        ("Otite estiva", 0.12),
        ("Intossicazione alimentare", 0.15),
        ("Crampi muscolari da caldo", 0.20),
    ],
    "Autunno": [
        ("Ricadute influenzali", 0.22),
        ("Raffreddore", 0.35),
        ("Dolori articolari da umidità", 0.25),
        ("Calo dell'umore autunnale", 0.18),
        ("Disturbi digestivi stagionali", 0.15),
        ("Infezioni cutanee autunnali", 0.12),
    ],
}


def check_seasonal_disease_trigger(
    game: "Game",
    person_id: int,
    nerbo_stat: int,
    traits: list[str],
    frustration: float,
) -> str | None:
    """Check if a person should contract a seasonal disease.
    
    Args:
        game: Game instance
        person_id: Person ID (0 = Federica, 1+ = roommates)
        nerbo_stat: Milano Nerbo stat (1-10)
        traits: List of trait names
        frustration: Current frustration level (0-100)
        
    Returns:
        Disease name if contracted, None otherwise
    """
    # Get current month from game time
    if not hasattr(game, "time") or not hasattr(game.time, "day"):
        return None
    
    # Calculate month from day (assume 30 days per month)
    month = ((game.time.day % 360) // 30) + 1
    season = get_season_from_month(month)
    
    # Get disease pool for current season
    disease_pool = SEASONAL_DISEASES.get(season, [])
    if not disease_pool:
        return None
    
    # Choose a random disease from pool
    disease_name, base_probability = random.choice(disease_pool)
    
    # Calculate modifiers
    probability = base_probability
    
    # Nerbo modifier: Higher nerbo = lower disease chance
    # Nerbo 1-3: +20%, Nerbo 4-6: neutral, Nerbo 7-10: -15%
    if nerbo_stat <= 3:
        probability += 0.20
    elif nerbo_stat >= 7:
        probability -= 0.15
    
    # Trait modifiers
    if "Salutista" in traits:
        probability -= 0.10
    if "Ipocondriaca" in traits:
        probability += 0.05  # More anxious, not actually weaker
    if "Atletico" in traits:
        probability -= 0.12
    
    # Frustration modifier: High stress weakens immune system
    if frustration >= 70:
        probability += 0.10
    elif frustration >= 50:
        probability += 0.05
    
    # Check if disease triggers
    if random.random() < probability:
        return disease_name
    
    return None


class SeasonalDiseaseSystem:
    """Manages seasonal disease triggering for all characters."""
    
    def __init__(self, game: "Game"):
        """Initialize seasonal disease system.
        
        Args:
            game: Game instance
        """
        self.game = game
        self.last_check_day = -1
        self.check_frequency_days = 3  # Check every 3 game days
    
    def update(self, dt: float) -> list:
        """Update seasonal disease system.
        
        Args:
            dt: Delta time (unused, uses game.time.day)
            
        Returns:
            Empty list (uses health_system directly)
        """
        if not hasattr(self.game, "time"):
            return []
        
        # Check if enough days have passed
        current_day = self.game.time.day
        if current_day - self.last_check_day < self.check_frequency_days:
            return []
        
        self.last_check_day = current_day
        
        # Check player (Federica)
        if hasattr(self.game, "fede") and hasattr(self.game, "health_system"):
            nerbo = getattr(self.game.fede.milano, "N", 5)
            traits = getattr(self.game.fede, "traits", [])
            frustration = getattr(self.game.fede.needs, "frustrazione", 50.0)
            
            disease = check_seasonal_disease_trigger(
                self.game, 0, nerbo, traits, frustration
            )
            if disease:
                self.game.health_system.contract_disease(0, disease)
        
        # Check NPCs/roommates
        if hasattr(self.game, "roommates") and hasattr(self.game, "health_system"):
            for idx, roommate in enumerate(self.game.roommates, start=1):
                nerbo = getattr(roommate.milano, "N", 5)
                traits = getattr(roommate, "traits", [])
                # NPCs don't have frustration tracked, use random 30-70
                frustration = random.uniform(30.0, 70.0)
                
                disease = check_seasonal_disease_trigger(
                    self.game, idx, nerbo, traits, frustration
                )
                if disease:
                    self.game.health_system.contract_disease(idx, disease)
        
        return []


def update(state: object = None, dt: float = 0.0) -> list:
    """Update events system (SystemsRegistry interface). Returns empty intent list."""
    return []


# Global event system
event_system = StatsGatedEventSystem()

# Register all events
event_system.register_event(EVENT_RESILIENCE)
event_system.register_event(EVENT_MISSED_LOTTERY)
event_system.register_event(EVENT_INTUITIVE_GAMBLE)
event_system.register_event(EVENT_CLEANING_SATISFACTION)
event_system.register_event(EVENT_CHAOS_AVALANCHE)
event_system.register_event(EVENT_CULINARY_JOY)
event_system.register_event(EVENT_BURNOUT)
event_system.register_event(EVENT_MEDIATION_SUCCESS)
event_system.register_event(EVENT_SOCIAL_DRAIN)
event_system.register_event(EVENT_BATHROOM_EMERGENCY)
