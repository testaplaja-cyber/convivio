"""Game state models: time, house, economy, lottery, news."""

from dataclasses import dataclass, field
from typing import TypedDict


class NPCTicket(TypedDict):
    owner: str
    numbers: list[int]


def clamp(v: float, lo: float, hi: float) -> float:
    """Clamp value between lo and hi."""
    return max(lo, min(hi, v))


# Import constants from config
try:
    from config.constants import DIRT_TICK_REAL_SECONDS
except ImportError:
    # Fallback if config not available
    DIRT_TICK_REAL_SECONDS = 45.0


@dataclass
class TimeState:
    """Stato temporale del gioco: giorno settimana, minuti in-game, eventi forzati."""

    day: int = 0
    minutes: float = 8 * 60
    last_forced_event_at_game_min: float = 8 * 60
    month_day: int = 1


@dataclass
class TimedEffect:
    """Effetto temporaneo che modifica bisogni e frustrazione."""

    effect_id: str
    remaining_minutes: float
    hunger_drift_per_min: float = 0.0
    sleep_drift_per_min: float = 0.0
    frustrazione_drift_per_min: float = 0.0
    expire_frustrazione: float = 0.0
    label: str = ""


@dataclass
class Progression:
    """Stato di progressione del giocatore."""

    level: int = 1
    house_name: str = "Monolocale Corvetto"


@dataclass
class HouseState:
    """Stato della casa: livello sporcizia tavolo e timer degrado."""

    dirt_points: int = 0
    boundary_state_at_1: str | None = None
    boundary_state_at_3: str | None = None
    dirt_tick_timer: float = DIRT_TICK_REAL_SECONDS

    def _roll_boundary_1(self) -> None:
        """Randomizza stato sporco a livello 1."""
        import random

        self.boundary_state_at_1 = "CLEAN" if random.random() < 0.5 else "DIRTY"

    def _roll_boundary_3(self) -> None:
        """Randomizza stato sporco a livello 3."""
        import random

        self.boundary_state_at_3 = "DIRTY" if random.random() < 0.5 else "CRUST"

    def add_dirt(self, amount_points: int = 1) -> None:
        """Aggiungi sporcizia."""
        old = self.dirt_points
        self.dirt_points = int(clamp(self.dirt_points + amount_points, 0, 4))

        if self.dirt_points == 1 and old != 1:
            self._roll_boundary_1()
        if self.dirt_points == 3 and old != 3:
            self._roll_boundary_3()

        if self.dirt_points < 1:
            self.boundary_state_at_1 = None
        if self.dirt_points < 3:
            self.boundary_state_at_3 = None

    def clean_table(self) -> None:
        """Pulisci il tavolo completamente."""
        self.dirt_points = 0
        self.boundary_state_at_1 = None
        self.boundary_state_at_3 = None
        self.dirt_tick_timer = DIRT_TICK_REAL_SECONDS

    def table_state(self) -> str:
        """Ritorna lo stato visuale del tavolo."""
        if self.dirt_points <= 0:
            return "CLEAN"
        if self.dirt_points == 1:
            if self.boundary_state_at_1 is None:
                self._roll_boundary_1()
            assert self.boundary_state_at_1 is not None
            return self.boundary_state_at_1
        if self.dirt_points == 2:
            return "DIRTY"
        if self.dirt_points == 3:
            if self.boundary_state_at_3 is None:
                self._roll_boundary_3()
            assert self.boundary_state_at_3 is not None
            return self.boundary_state_at_3
        return "CRUST"


@dataclass
class BankState:
    """Stato del conto bancario del giocatore."""

    saldo: float = 20000.0
    ultimo_movimento: str = ""
    history: list[tuple[str, float, str]] = field(default_factory=list)

    def spend(self, amount: float, reason: str) -> bool:
        """Spendi denaro se disponibile."""
        if self.saldo >= amount:
            self.saldo -= amount
            self.ultimo_movimento = f"-{amount:.2f}€ {reason}"
            self.history.append(("", -amount, reason))  # fmt_time(0) will be called in main
            if len(self.history) > 10:
                self.history.pop(0)
            return True
        return False

    def earn(self, amount: float, reason: str) -> None:
        """Guadagna denaro."""
        self.saldo += amount
        self.ultimo_movimento = f"+{amount:.2f}€ {reason}"
        self.history.append(("", amount, reason))
        if len(self.history) > 10:
            self.history.pop(0)

    def withdraw(self, amount: float, reason: str) -> bool:
        """Alias for `spend` used by some callers (keeps backwards compatibility)."""
        return self.spend(amount, reason)


@dataclass
class RentState:
    """Stato dell'affitto."""

    affitto: float = 1000.0
    giorni_mancanti: int = 7
    insoluto: bool = False

    def tick_day(self) -> None:
        """Decrementa giorni mancanti."""
        self.giorni_mancanti -= 1


@dataclass
class BunduState:
    """Stato del bundu (gioco di scommessa)."""

    livello: int = 0
    giorni: int = 0


@dataclass
class LotteryState:
    """Stato della lotteria."""

    numbers: list[int] = field(default_factory=list)
    last_draw_day: int = -1
    last_draw_game_minutes: float = -1440.0
    has_ticket: bool = False
    winning_numbers: list[int] = field(default_factory=list)
    last_winnings: float = 0.0
    total_spent: float = 0.0
    total_won: float = 0.0

    # Biglietti NPC (superenalotto multiplo)
    npc_tickets: list[NPCTicket] = field(default_factory=list)

    # Contatori per sblocchi per persona
    tickets_by_person: dict[str, int] = field(default_factory=dict)
    scratch_played_by_person: dict[str, int] = field(default_factory=dict)
    dieci_played_by_person: dict[str, int] = field(default_factory=dict)

    # Evita doppio processing estrazioni
    last_processed_draw_day: int = -1

    # Statistiche
    # Accept either legacy 3-tuples (day, matches, winnings) or
    # modern 4-tuples (day, matches, winnings, player_nums)
    winning_history: list[tuple[int, int, float, list[int]] | tuple[int, int, float]] = field(
        default_factory=list
    )
    number_frequency: dict[int, int] = field(default_factory=dict)
    consecutive_wins: int = 0
    consecutive_losses: int = 0
    # Optional cooldown field referenced by game logic
    cooldown_days: int = 0


@dataclass
class NewsState:
    """Stato delle notizie nel gioco."""

    last_check_game_min: float = 0.0
    last_sports_check_day: int = -1
    articles: list[tuple[str, str, float]] = field(default_factory=list)
    milan_last_result: str | None = None


# ============================================================
# CONSOLIDATED STATE CLASSES (Fase Refactoring 2026-02-02)
# ============================================================


@dataclass
class CharacterState:
    """Consolidated character state: personality, needs, inventory, recipes."""

    # Character reference (Federica dataclass)
    # NOTE: Store reference or basic info
    name: str = "Federica"
    region: str = "Milano"
    favorite_team: str = ""

    # Inventory: list of Item objects
    inventory: list = field(default_factory=list)

    # Learned recipes: set of recipe names
    learned_recipes: set = field(default_factory=set)

    # Stats and needs delegated to character.Federica
    # (This is just a wrapper for consolidation)


@dataclass
class FoodStorageState:
    """Consolidated food storage: fridge, pantry, delivery cart, cooking."""

    # Fridge contents
    fridge_items: list = field(default_factory=list)

    # Pantry contents
    pantry_items: list = field(default_factory=list)

    # Active delivery cart
    spesa_cart: dict[str, int] = field(default_factory=dict)
    spesa_last_sel: int = 0  # Track menu selection for UX


@dataclass
class EnvironmentState:
    """Consolidated environment: window, weather, rare flags."""

    # Window state
    window_cleanliness: float = 1.0  # 0..1
    last_clean_day: int = 0
    wind_chain_step: int = 0
    wind_chain_start_game_min: float = 0.0

    # Weather
    weather_kind: str = "Sereno"  # Sereno, Nuvoloso, Pioggia, etc.
    next_change_game_min: float = 360.0

    # Rare flags / special states
    tv_cooking_show_today_shown: bool = False
    tv_lotto_draw_today: bool = False
