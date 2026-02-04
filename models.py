"""
CONVIVIO - Game Models
Dataclasses and game state models
"""

from collections.abc import Callable
from dataclasses import dataclass, field
import json
import os
import random
from typing import Any

import pygame
import logging

logger = logging.getLogger(__name__)

# Import constants from config
from config import (
    DAILY_MEALS_REQUIRED,
    DAILY_SLEEP_REQUIRED_HOURS,
    DIRT_TICK_REAL_SECONDS,
    FOOD_DECAY_FRIDGE_MULT,
    FOOD_DECAY_MINUTES_PER_QUALITY,
    FOOD_DECAY_WRONG_LOCATION_MULT,
    SAVE_PATH,
)

# Import data from data_food
from data_food import FRIDGE_SEED_FOODS, PANTRY_SEED_FOODS


# =========================================================
# UTILITY FUNCTIONS
# =========================================================
def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def fmt_time(game_minutes: float) -> str:
    h = int(game_minutes // 60) % 24
    m = int(game_minutes % 60)
    return f"{h:02d}:{m:02d}"


# =========================================================
# CHARACTER & LEVEL MODELS
# =========================================================
@dataclass
class Character:
    """Definisce un personaggio/protagonista"""

    name: str
    age: int
    job: str
    personality_trait: str  # Es: "Precario", "Studente", "Medico", etc.
    initial_money: float
    asset_name: str = (
        "federica_front"  # Nome asset sprite (usa Federica come default visuale per ora)
    )


@dataclass
class Level:
    """Definisce una struttura di un livello"""

    level_num: int
    protagonist: Character
    location_name: str  # Nome della casa (Es: "Monolocale Corvetto")
    location_description: str
    num_roommates: int
    roommates: list[Character] = field(default_factory=list)
    difficulty_multiplier: float = 1.0  # Per scalare i costi/difficoltà


        initial_money=0,
    ),
    Character(
        name="Simone",
        age=34,
        job="Consulente Finanziario",
        personality_trait="Freddo calcolatore",
        initial_money=0,
    ),
    Character(
        name="Giulia",
        age=27,
        job="Odiatrice Seriale",
        personality_trait="Tossica e critica",
        initial_money=0,
    ),
]

ROOMMATES_LEVEL_7 = [
    Character(
        name="Dr. Rossi",
        age=38,
        job="Medico Chirurgo",
        personality_trait="Meticoloso",
        initial_money=0,
    ),
    Character(
        name="Rosa",
        age=41,
        job="Farmacista",
        personality_trait="Attenta ai dettagli",
        initial_money=0,
    ),
    Character(
        name="Prof. Mariotti",
        age=52,
        job="Docente Università",
        personality_trait="Intellettuale",
        initial_money=0,
    ),
    Character(
        name="Mara",
        age=31,
        job="Attivista Ambientale",
        personality_trait="Passionale",
        initial_money=0,
    ),
    Character(
        name="Andrea",
        age=28,
        job="Volontario ONG",
        personality_trait="Altruista",
        initial_money=0,
    ),
    Character(
        name="Sofia",
        age=35,
        job="Nutrizionista",
        personality_trait="Pedante salutista",
        initial_money=0,
    ),
]

ROOMMATES_LEVEL_8 = [
    Character(
        name="Tony",
        age=40,
        job="Spacciatore",
        personality_trait="Pericoloso ma affascinante",
        initial_money=0,
    ),
    Character(
        name="Marco M.",
        age=33,
        job="Ladro Professionista",
        personality_trait="Affabile ma sleale",
        initial_money=0,
    ),
    Character(
        name="Onorevole Gallo",
        age=58,
        job="Politico Corrotto",
        personality_trait="Falso cordiale",
        initial_money=0,
    ),
    Character(
        name="Renato",
        age=50,
        job="Handyman Tuttofare",
        personality_trait="Saggio pratico",
        initial_money=0,
    ),
    Character(
        name="Tenente Moretti",
        age=44,
        job="Carabiniere U.C.",
        personality_trait="Misterioso vigile",
        initial_money=0,
    ),
    Character(
        name="Silvana",
        age=47,
        job="Gatta Morta",
        personality_trait="Falsa ipocrita",
        initial_money=0,
    ),
    Character(
        name="Bep",
        age=62,
        job="Alcolista Sociale",
        personality_trait="Amorevole ma ubriaco",
        initial_money=0,
    ),
]

ROOMMATES_LEVEL_9 = [
    Character(
        name="Padre Benedetto",
        age=70,
        job="Frate Cistercense",
        personality_trait="Mistico contemplativo",
        initial_money=0,
    ),
    Character(
        name="Suor Margherita",
        age=65,
        job="Suora Benedettina",
        personality_trait="Pratica amorevole",
        initial_money=0,
    ),
    Character(
        name="Eremita Paolo",
        age=75,
        job="Eremita",
        personality_trait="Solitario saggio",
        initial_money=0,
    ),
    Character(
        name="Fratello Antonio",
        age=48,
        job="Monaco Lavoratore",
        personality_trait="Laborioso sereno",
        initial_money=0,
    ),
    Character(
        name="Pia",
        age=60,
        job="Diacono Laico",
        personality_trait="Spirituale devoto",
        initial_money=0,
    ),
    Character(
        name="Fra' Girolamo",
        age=82,
        job="Priore Anziano",
        personality_trait="Autorevole paternale",
        initial_money=0,
    ),
    Character(
        name="Sorella Caterina",
        age=58,
        job="Infermiera Religiosa",
        personality_trait="Misericordiosa",
        initial_money=0,
    ),
    Character(
        name="Novizio Marco",
        age=22,
        job="Novizio Monastico",
        personality_trait="Cercatore spirituale",
        initial_money=0,
    ),
]

ROOMMATES_LEVEL_10 = [
    Character(
        name="Federica",
        age=23,
        job="Consulente Marketing",
        personality_trait="Socievole",
        initial_money=0,
    ),
    Character(
        name="Giuseppe",
        age=68,
        job="Pensionato",
        personality_trait="Saggio",
        initial_money=0,
    ),
    Character(
        name="Lorenzo",
        age=21,
        job="Studente Fuori Sede",
        personality_trait="Disordinato",
        initial_money=0,
    ),
    Character(
        name="Chiara",
        age=23,
        job="Influencer",
        personality_trait="Narcisista",
        initial_money=0,
    ),
    Character(
        name="Dr. Rossi",
        age=38,
        job="Medico",
        personality_trait="Meticoloso",
        initial_money=0,
    ),
    Character(
        name="Mara",
        age=31,
        job="Attivista",
        personality_trait="Passionale",
        initial_money=0,
    ),
    Character(
        name="Tony",
        age=40,
        job="Spacciatore",
        personality_trait="Affascinante",
        initial_money=0,
    ),
    Character(
        name="Padre Benedetto",
        age=70,
        job="Frate",
        personality_trait="Mistico",
        initial_money=0,
    ),
    Character(
        name="Alessandra",
        age=29,
        job="Produttrice TV",
        personality_trait="Host",
        initial_money=0,
    ),
]

# Lista completa dei 10 livelli
LEVELS = [
    Level(
        level_num=1,
        protagonist=PROTAGONIST_LEVEL_1,
        location_name="Monolocale Corvetto",
        location_description="Milano sud: spazioso monolocale in zona operaia, tranquillo",
        num_roommates=0,
        roommates=ROOMMATES_LEVEL_1,
        difficulty_multiplier=0.8,
    ),
    Level(
        level_num=2,
        protagonist=PROTAGONIST_LEVEL_2,
        location_name="Bilocale Bovisa",
        location_description="Milano nord: bilocale in area universitaria, un po' rumorosa",
        num_roommates=1,
        roommates=ROOMMATES_LEVEL_2,
        difficulty_multiplier=1.0,
    ),
    Level(
        level_num=3,
        protagonist=PROTAGONIST_LEVEL_3,
        location_name="Trilocale Lambrate",
        location_description="Milano est: trilocale con storia, tre generazioni diverse",
        num_roommates=2,
        roommates=ROOMMATES_LEVEL_3,
        difficulty_multiplier=1.2,
    ),
    Level(
        level_num=4,
        protagonist=PROTAGONIST_LEVEL_4,
        location_name="Ringhiera Navigli",
        location_description="Milano centro: appartamento tipico con atmosfera bohémien",
        num_roommates=3,
        roommates=ROOMMATES_LEVEL_4,
        difficulty_multiplier=1.4,
    ),
    Level(
        level_num=5,
        protagonist=PROTAGONIST_LEVEL_5,
        location_name="Mansarda Porta Venezia",
        location_description="Milano est: mansarda elegante con carattere, famiglia mista",
        num_roommates=4,
        roommates=ROOMMATES_LEVEL_5,
        difficulty_multiplier=1.6,
    ),
    Level(
        level_num=6,
        protagonist=PROTAGONIST_LEVEL_6,
        location_name="Loft Isola",
        location_description="Milano nord: loft moderno e lussuoso, professionisti vari",
        num_roommates=5,
        roommates=ROOMMATES_LEVEL_6,
        difficulty_multiplier=1.8,
    ),
    Level(
        level_num=7,
        protagonist=PROTAGONIST_LEVEL_7,
        location_name="Appartamento Città Studi",
        location_description="Milano est: appartamento universitario, persone consapevoli e colte",
        num_roommates=6,
        roommates=ROOMMATES_LEVEL_7,
        difficulty_multiplier=2.0,
    ),
    Level(
        level_num=8,
        protagonist=PROTAGONIST_LEVEL_8,
        location_name="Palazzone San Siro",
        location_description="Milano ovest: grande palazzo popolare, microcosmo di conflitti",
        num_roommates=7,
        roommates=ROOMMATES_LEVEL_8,
        difficulty_multiplier=2.2,
    ),
    Level(
        level_num=9,
        protagonist=PROTAGONIST_LEVEL_9,
        location_name="Il Convento - Fuori Porta",
        location_description="Fuori Milano: monastero con comunità contemplativa e lavorativa",
        num_roommates=8,
        roommates=ROOMMATES_LEVEL_9,
        difficulty_multiplier=1.5,
    ),
    Level(
        level_num=10,
        protagonist=PROTAGONIST_LEVEL_10,
        location_name="Villa CityLife - Grande Fratello",
        location_description="Milano centro: villa lussuosa con cast misto di personaggi celebri",
        num_roommates=9,
        roommates=ROOMMATES_LEVEL_10,
        difficulty_multiplier=2.5,
    ),
]


# =========================================================
# SPIRIT & ARCHETYPES
# =========================================================
@dataclass
class Spirit:
    socialita: int = 0
    portafoglio: int = 0
    intuito: int = 0
    resistenza: int = 0
    iniziativa: int = 0
    territorio: int = 0


@dataclass
class Archetypes:
    figlio_di_papa: bool = True
    superficiale: bool = True
    intollerante: bool = True
    disilluso_urbano: bool = True
    cinico: bool = True


# =========================================================
# NEEDS SYSTEM
# =========================================================
@dataclass
class Needs:
    # Start with needs around 70% and high frustration as requested
    meals_today: float = 2.1  # ~70% of DAILY_MEALS_REQUIRED (3)
    sleep_today_hours: float = 6.3  # ~70% of DAILY_SLEEP_REQUIRED_HOURS (9)
    frustrazione: float = 8.0

    # All satisfaction levels: 0..1 where 1.0 = fully satisfied, 0.0 = urgent need
    # hygiene_today: 1.0 = perfectly clean, decays over time
    # bathroom_today: 1.0 = no need, increases when need rises
    hygiene_today: float = 0.7  # ~70% clean, matches "70% satisfied" display
    bathroom_today: float = 0.3  # ~30% urgent, matches "70% satisfied" display

    def hunger_level(self) -> float:
        return clamp(self.meals_today / DAILY_MEALS_REQUIRED, 0.0, 1.0)

    def sleep_level(self) -> float:
        return clamp(self.sleep_today_hours / DAILY_SLEEP_REQUIRED_HOURS, 0.0, 1.0)

    def hygiene_level(self) -> float:
        return clamp(self.hygiene_today, 0.0, 1.0)

    def bathroom_level(self) -> float:
        return clamp(1.0 - self.bathroom_today, 0.0, 1.0)


# =========================================================
# TIME & PROGRESSION
# =========================================================
@dataclass
class TimeState:
    day: int = 0
    minutes: float = 8 * 60
    last_forced_event_at_game_min: float = 8 * 60
    month_day: int = 1


@dataclass
class Progression:
    level: int = 1
    house_name: str = "Monolocale Corvetto"


# =========================================================
# ITEMS & INVENTORY
# =========================================================
@dataclass
class Item:
    name: str  # "Portafoglio", "Chiavi"
    item_type: str  # "wallet", "keys"
    description: str = ""
    in_inventory: bool = False  # Se è in inventario o sul tavolo
    world_pos: pygame.Rect | None = None  # Posizione se sul tavolo


# =========================================================
# HOUSE & FURNITURE STATE
# =========================================================
@dataclass
class HouseState:
    dirt_points: int = 0
    boundary_state_at_1: str | None = None
    boundary_state_at_3: str | None = None
    dirt_tick_timer: float = DIRT_TICK_REAL_SECONDS

    def _roll_boundary_1(self):
        self.boundary_state_at_1 = "CLEAN" if random.random() < 0.5 else "DIRTY"

    def _roll_boundary_3(self):
        self.boundary_state_at_3 = "DIRTY" if random.random() < 0.5 else "CRUST"

    def add_dirt(self, amount_points: int = 1):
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

    def clean_table(self):
        self.dirt_points = 0
        self.boundary_state_at_1 = None
        self.boundary_state_at_3 = None
        self.dirt_tick_timer = DIRT_TICK_REAL_SECONDS

    def table_state(self) -> str:
        if self.dirt_points <= 0:
            return "CLEAN"
        if self.dirt_points == 1:
            if self.boundary_state_at_1 is None:
                self._roll_boundary_1()
            return self.boundary_state_at_1
        if self.dirt_points == 2:
            return "DIRTY"
        if self.dirt_points == 3:
            if self.boundary_state_at_3 is None:
                self._roll_boundary_3()
            return self.boundary_state_at_3
        return "CRUST"


# =========================================================
# FOOD SYSTEM
# =========================================================
@dataclass
class FoodItem:
    name: str
    nutrition: float
    created_game_min: float
    base_quality: int
    source: str = "fridge"  # fridge/delivery
    stored_in_fridge: bool = True
    correct_storage: str = "fridge"  # Where this food should be stored (fridge/pantry)
    correct_ingredients: bool = False  # Whether this cooked dish used correct recipe ingredients
    is_raw: bool = False  # Se è ingrediente crudo (non mangiabile)

    def age_game_minutes(self, now_game_min: float) -> float:
        return max(0.0, now_game_min - self.created_game_min)

    def temperature(self, now_game_min: float) -> str:
        if self.stored_in_fridge:
            return "freddo"
        age = self.age_game_minutes(now_game_min)
        if age <= 25:
            return "caldo"
        if age <= 90:
            return "tiepido"
        return "freddo"

    def is_in_wrong_location(self) -> bool:
        """Check if food is stored in wrong place (should be in fridge but in pantry, etc.)"""
        if self.correct_storage == "fridge" and not self.stored_in_fridge:
            return True
        if self.correct_storage == "pantry" and self.stored_in_fridge:
            return True
        return False

    def effective_quality(self, now_game_min: float) -> int:
        age = self.age_game_minutes(now_game_min)
        # Base decay multiplier
        if self.stored_in_fridge:
            mult = FOOD_DECAY_FRIDGE_MULT
        else:
            mult = 1.0
        # Increase decay if in wrong location
        if self.is_in_wrong_location():
            mult *= FOOD_DECAY_WRONG_LOCATION_MULT
        dec = int((age * mult) // FOOD_DECAY_MINUTES_PER_QUALITY)
        return int(clamp(self.base_quality - dec, 0, 2))


@dataclass
class FridgeState:
    items: list[FoodItem] = field(default_factory=list)

    def seed_if_empty(self, now_game_min: float):
        if self.items:
            return
        for name, nutr, q in FRIDGE_SEED_FOODS:
            self.items.append(
                FoodItem(
                    name=name,
                    nutrition=nutr,
                    created_game_min=now_game_min,
                    base_quality=q,
                    source="fridge",
                    stored_in_fridge=True,
                    correct_storage="fridge",
                    is_raw=False,  # Questi sono piatti già cotti
                )
            )


@dataclass
class PantryState:
    items: list[FoodItem] = field(default_factory=list)

    def seed_if_empty(self, now_game_min: float):
        if self.items:
            return
        for name, nutr, q in PANTRY_SEED_FOODS:
            self.items.append(
                FoodItem(
                    name=name,
                    nutrition=nutr,
                    created_game_min=now_game_min,
                    base_quality=q,
                    source="pantry",
                    stored_in_fridge=False,
                    correct_storage="pantry",
                )
            )


# =========================================================
# WINDOW & WEATHER
# =========================================================
@dataclass
class WindowState:
    dirt: float = 0.78  # 0..1
    last_clean_day: int = 0

    wind_chain_active: bool = False
    wind_chain_step: int = 0
    wind_chain_start_game_min: float = 0.0


@dataclass
class WeatherState:
    kind: str = "clear"  # clear/rain/wind/storm/hail
    next_change_game_min: float = 10 * 60


# =========================================================
# RARE EVENTS
# =========================================================
@dataclass
class RareState:
    flags: dict[str, bool] = field(default_factory=dict)

    def seen(self, key: str) -> bool:
        return bool(self.flags.get(key, False))

    def mark(self, key: str):
        self.flags[key] = True


# =========================================================
# MAIN CHARACTER (FEDERICA)
# =========================================================
@dataclass
class Federica:
    name: str = "Federica"
    job: str = "Consulente Marketing"
    personality: str = "Socievole"
    spirit: Spirit = field(default_factory=Spirit)
    arch: Archetypes = field(default_factory=Archetypes)
    needs: Needs = field(default_factory=Needs)
    body: pygame.Rect | None = None
    facing: str = "front"  # front/left/right/back

    # Inventario
    inventory: list[Item] = field(default_factory=list)

    # Animazione
    animation_state: str = "idle"  # idle/walking/eating/sleeping/upset
    animation_timer: float = 0.0
    bob_offset: float = 0.0  # Per bobbing idle
    bob_direction: int = 1  # Per bobbing idle

    def mood_tag(self) -> str:
        s = self.needs.sleep_level()
        h = self.needs.hunger_level()
        hy = self.needs.hygiene_level()
        b = self.needs.bathroom_level()
        f = self.needs.frustrazione

        if b > 0.92:
            return "emergenza"
        if s > 0.80:
            return "stremata"
        if h > 0.80:
            return "affamata"
        if hy > 0.75:
            return "sporca"
        if f > 2.0:
            return "al limite"
        if f > 1.0:
            return "nervosa"
        return "ok"

    def voice(self, raw: str) -> str:
        s = self.needs.sleep_level()
        h = self.needs.hunger_level()
        f = self.needs.frustrazione

        t = raw.strip()
        if f > 1.5:
            t = t.replace("forse", "no").replace("un attimo", "basta")
        if s > 0.75 or h > 0.75:
            pass
        return t if t.endswith(".") else t + "."

    def add_frustrazione(self, amount: float):
        mult = 1.0
        if self.arch.intollerante:
            mult *= 1.18
        self.needs.frustrazione = max(0.0, self.needs.frustrazione + amount * mult)

    def add_meal(self, amount: float):
        self.needs.meals_today = clamp(self.needs.meals_today + amount, 0.0, DAILY_MEALS_REQUIRED)

    def add_sleep(self, hours: float):
        self.needs.sleep_today_hours = clamp(
            self.needs.sleep_today_hours + hours, 0.0, DAILY_SLEEP_REQUIRED_HOURS
        )

    def set_animation(self, state: str):
        """Imposta lo stato di animazione"""
        if self.animation_state != state:
            self.animation_state = state
            self.animation_timer = 0.0
            self.bob_offset = 0.0
            self.bob_direction = 1


# =========================================================
# UI & DIALOGUE
# =========================================================
@dataclass
class Choice:
    label: str
    action: str
    data: Any = None
    disabled: bool = False
    reason: str = ""


@dataclass
class Dialogue:
    open: bool = False
    title: str = ""
    lines: list[str] = field(default_factory=list)
    choices: list[Choice] = field(default_factory=list)
    sel: int = 0

    def show(self, title: str, lines: list[str], choices: list[Choice]):
        self.open = True
        self.title = title
        self.lines = list(lines)
        self.choices = list(choices)
        self.sel = 0

    def close(self):
        self.open = False


# =========================================================
# DELIVERY SYSTEM
# =========================================================
@dataclass
class DeliveryState:
    active: bool = False
    food: str | None = None
    hot: bool = False
    nutrition: float = 0.0
    cost: float = 0.0

    quality: int = 1  # 0..2
    ordered_at_real: float = 0.0
    eta_real: float = 0.0

    arrived: bool = False
    arrived_at_real: float = 0.0

    picked_up: bool = False
    lost: bool = False

    # For spesa (groceries) - list of items to organize
    spesa_items: list[tuple[str, int]] = field(default_factory=list)  # [(name, quantity), ...]
    spesa_current_index: int = 0  # Which item is currently being organized
    spesa_wrong_placements: dict[str, int] = field(
        default_factory=dict
    )  # Track wrong placements per ingredient

    def reset(self):
        self.__dict__.update(DeliveryState().__dict__)


# =========================================================
# EVENT ENGINE
# =========================================================
@dataclass
class EventContext:
    fede: Federica
    time: TimeState
    house: HouseState
    delivery: DeliveryState
    real_elapsed: float


@dataclass
class GameEvent:
    id_base: str
    variant: str
    category: str
    weight_day: float
    weight_night: float
    title: str
    lines: Callable[[EventContext], list[str]]
    choices: Callable[[EventContext], list[Choice]]
    on_open: Callable[[EventContext], None] = lambda ctx: None


# =========================================================
# ECONOMY SYSTEM
# =========================================================
@dataclass
class BankState:
    saldo: float = 20000.0
    ultimo_movimento: str = ""
    history: list[tuple[str, float, str]] = field(default_factory=list)  # (time, amount, reason)

    def spend(self, amount: float, reason: str) -> bool:
        if self.saldo >= amount:
            self.saldo -= amount
            self.ultimo_movimento = f"-{amount:.2f}€ {reason}"
            # registra nello storico
            self.history.append((fmt_time(0), -amount, reason))
            if len(self.history) > 10:
                self.history.pop(0)
            return True
        return False

    def earn(self, amount: float, reason: str):
        self.saldo += amount
        self.ultimo_movimento = f"+{amount:.2f}€ {reason}"
        self.history.append((fmt_time(0), amount, reason))
        if len(self.history) > 10:
            self.history.pop(0)


@dataclass
class RentState:
    affitto: float = 1000.0
    giorni_mancanti: int = 7
    insoluto: bool = False

    def tick_day(self):
        self.giorni_mancanti -= 1


@dataclass
class BunduState:
    livello: int = 0  # 0=assente, 1=25€, 2=50€, 3=100€
    giorni: int = 0


@dataclass
class LotteryState:
    numbers: list[int] = field(default_factory=list)  # Numeri giocati (1..90)
    last_draw_day: int = -1  # Ultimo giorno in cui abbiamo controllato l'estrazione
    has_ticket: bool = False  # Ha un biglietto attivo per questa settimana
    winning_numbers: list[int] = field(default_factory=list)  # Numeri estratti
    last_winnings: float = 0.0  # Ultima vincita
    total_spent: float = 0.0  # Totale speso in biglietti
    total_won: float = 0.0  # Totale vinto

    # Statistiche
    winning_history: list[tuple[int, int, float, list[int]]] = field(
        default_factory=list
    )  # (day, matches, winnings, player_numbers) - ultimi 20
    number_frequency: dict[int, int] = field(
        default_factory=dict
    )  # Conteggio estrazioni per numero
    consecutive_wins: int = 0  # Quante vincite di fila
    consecutive_losses: int = 0  # Quante perdite di fila


@dataclass
class NewsState:
    last_check_game_min: float = 0.0
    last_sports_check_day: int = -1
    articles: list[tuple[str, str, float]] = field(
        default_factory=list
    )  # (headline, sentiment, timestamp) - ultimi 10
    milan_last_result: str | None = None  # "win", "loss", "draw" o None


# =========================================================
# SAVE/LOAD FUNCTIONS
# =========================================================
def load_save() -> dict[str, Any]:
    """Carica il salvataggio dal file, se esiste"""
    if not os.path.exists(SAVE_PATH):
        return {"rare": {}, "window": {}, "weather": {}, "fridge": {}, "pantry": {}}

    try:
        with open(SAVE_PATH, encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.debug("load_save failed: %s", e, exc_info=True)
        return {"rare": {}, "window": {}, "weather": {}, "fridge": {}, "pantry": {}}
# -----------------------------------------------------------------------------
# Use canonical protagonist/levels definitions from `models.meta` when available
try:
    from models.meta import (
        PROTAGONIST_LEVEL_1,
        PROTAGONIST_LEVEL_2,
        PROTAGONIST_LEVEL_3,
        PROTAGONIST_LEVEL_4,
        PROTAGONIST_LEVEL_5,
        PROTAGONIST_LEVEL_6,
        PROTAGONIST_LEVEL_7,
        PROTAGONIST_LEVEL_8,
        PROTAGONIST_LEVEL_9,
        PROTAGONIST_LEVEL_10,
        LEVELS,
    )
except Exception as e:
    # If import fails, keep local definitions (fallback)
    logger.debug("models.meta import failed, using local defaults: %s", e, exc_info=True)


def save_state(payload: dict[str, Any]) -> None:
    """Salva lo stato del gioco su file"""
    try:
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.exception("save_state failed: %s", e, exc_info=True)
