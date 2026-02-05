"""Character models: Federica, needs, personality, MILANO stats."""

from dataclasses import dataclass, field
import logging

import pygame

logger = logging.getLogger(__name__)

from models.archetypes import compute_archetype


# Import helper function from main
def clamp(v: float, lo: float, hi: float) -> float:
    """Clamp value between lo and hi."""
    return max(lo, min(hi, v))


# Import constants from config
try:
    from config.constants import DAILY_MEALS_REQUIRED, DAILY_SLEEP_REQUIRED_HOURS
except ImportError:
    # Fallback if config not available
    DAILY_MEALS_REQUIRED = 3.0
    DAILY_SLEEP_REQUIRED_HOURS = 9.0


@dataclass
class MILANO:
    """6-stat personality system: M.I.L.A.N.O.

    Stats range 1-10 representing different personality dimensions.
    """

    multitasking: int = 1
    intuito: int = 1
    leadership: int = 1
    ambizione: int = 1
    nerbo: int = 1
    opportunismo: int = 1

    def to_dict(self) -> dict[str, int]:
        """Return MILANO stats as a dict with M/I/L/A/N/O keys."""
        return {
            "M": self.multitasking,
            "I": self.intuito,
            "L": self.leadership,
            "A": self.ambizione,
            "N": self.nerbo,
            "O": self.opportunismo,
        }


# Backward compatibility alias
Spirit = MILANO


@dataclass
class Archetypes:
    """Definisce gli archetipi/tratti del personaggio."""

    figlio_di_papa: bool = True
    superficiale: bool = True
    intollerante: bool = True
    disilluso_urbano: bool = True
    cinico: bool = True


@dataclass
class Needs:
    """Traccia i bisogni del personaggio: fame, sonno, igiene, bagno, frustrazione."""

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
        """Return hunger as 0..1 where 1.0 = satiated, 0.0 = starving."""
        return clamp(self.meals_today / DAILY_MEALS_REQUIRED, 0.0, 1.0)

    def sleep_level(self) -> float:
        """Return sleep as 0..1 where 1.0 = rested, 0.0 = exhausted."""
        return clamp(self.sleep_today_hours / DAILY_SLEEP_REQUIRED_HOURS, 0.0, 1.0)

    def hygiene_level(self) -> float:
        """Return hygiene as 0..1 where 1.0 = clean, 0.0 = filthy."""
        return clamp(self.hygiene_today, 0.0, 1.0)

    def bathroom_level(self) -> float:
        """Return bathroom urgency as 0..1 where 1.0 = urgent, 0.0 = none."""
        return clamp(1.0 - self.bathroom_today, 0.0, 1.0)


@dataclass
class Item:
    """Oggetto raccoglibile (portafoglio, chiavi) con posizione nel mondo o inventario."""

    name: str  # "Portafoglio", "Chiavi"
    item_type: str  # "wallet", "keys"
    description: str = ""
    in_inventory: bool = False  # Se è in inventario o sul tavolo
    world_pos: pygame.Rect | None = None  # Posizione se sul tavolo


@dataclass
class Federica:
    """Il personaggio principale - il giocatore."""

    name: str = "Federica"
    region: str = "Toscana"  # Regione di provenienza (per dialetto, traits)
    job: str = "Consulente Marketing"
    personality: str = "Socievole"
    favorite_team: str | None = None  # "milan", "inter", "juventus", "udinese", "none"
    traits: list[str] = field(default_factory=list)
    inventory: list[Item] = field(default_factory=list)
    milano: dict[str, int] = field(
        default_factory=lambda: {
            "M": 1,
            "I": 1,
            "L": 1,
            "A": 1,
            "N": 1,
            "O": 1,
        }
    )
    archetype: str = "Nessuno"
    milano_profile: MILANO = field(default_factory=MILANO)
    arch: Archetypes = field(default_factory=Archetypes)
    needs: Needs = field(default_factory=Needs)
    body: pygame.Rect | None = None
    facing: str = "front"  # front/left/right/back
    # Animation/internal state
    animation_state: str = "idle"
    animation_timer: float = 0.0
    bob_offset: float = 0.0
    bob_direction: int = 1

    def __post_init__(self) -> None:
        # Attempt to enrich character from traits loader; keep fallbacks
        try:
            from models.traits_loader import load_traits_for

            traits, milano_vals, arche = load_traits_for(self.name)
            if traits:
                self.traits = traits
            if isinstance(milano_vals, dict):
                for k, v in milano_vals.items():
                    try:
                        self.milano[str(k)] = int(v)
                    except Exception as e:
                        logger.debug(
                            "Failed parsing milano value %s=%s for %s: %s",
                            k,
                            v,
                            self.name,
                            e,
                            exc_info=True,
                        )
                # update milano_profile dataclass
                try:
                    self.milano_profile = MILANO(
                        multitasking=int(self.milano.get("M", 1)),
                        intuito=int(self.milano.get("I", 1)),
                        leadership=int(self.milano.get("L", 1)),
                        ambizione=int(self.milano.get("A", 1)),
                        nerbo=int(self.milano.get("N", 1)),
                        opportunismo=int(self.milano.get("O", 1)),
                    )
                except Exception as e:
                    logger.debug(
                        "Failed to update milano_profile for %s: %s", self.name, e, exc_info=True
                    )
            # if loader returned an archetype, prefer it
            if isinstance(arche, str) and arche:
                self.archetype = arche
        except Exception as e:
            # keep backward compatibility on any loader error
            logger.debug("traits_loader failed for %s: %s", self.name, e, exc_info=True)

        # Compute archetype from traits + milano if not already set
        try:
            if not (
                isinstance(self.archetype, str) and self.archetype and self.archetype != "Nessuno"
            ):
                self.archetype = compute_archetype(self.traits, self.milano)
        except Exception as e:
            logger.debug("compute_archetype failed for %s: %s", self.name, e, exc_info=True)
            self.archetype = "Nessuno"

    def mood_tag(self) -> str:
        """Ritorna tag del mood (ok, nervosa, al limite, affamata, stremata, etc)."""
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
        """Filtra il dialogo in base allo stato emotivo."""
        s = self.needs.sleep_level()
        h = self.needs.hunger_level()
        f = self.needs.frustrazione

        t = raw.strip()
        if f > 1.5:
            t = t.replace("forse", "no").replace("un attimo", "basta")
        if s > 0.75 or h > 0.75:
            pass
        return t if t.endswith(".") else t + "."

    def add_frustrazione(self, amount: float) -> None:
        """Aggiungi frustrazione, moltiplicato per archetipi."""
        mult = 1.0
        if self.arch.intollerante:
            mult *= 1.18
        self.needs.frustrazione = max(0.0, self.needs.frustrazione + amount * mult)

    def add_meal(self, amount: float) -> None:
        """Aggiungi pasti, clamped a [0, DAILY_MEALS_REQUIRED]."""
        self.needs.meals_today = clamp(self.needs.meals_today + amount, 0.0, DAILY_MEALS_REQUIRED)

    def add_sleep(self, hours: float) -> None:
        """Aggiungi ore di sonno, clamped a [0, DAILY_SLEEP_REQUIRED_HOURS]."""
        self.needs.sleep_today_hours = clamp(
            self.needs.sleep_today_hours + hours, 0.0, DAILY_SLEEP_REQUIRED_HOURS
        )

    def set_animation(self, state: str) -> None:
        """Imposta lo stato di animazione."""
        if self.animation_state != state:
            self.animation_state = state
            self.animation_timer = 0.0
            self.bob_offset = 0.0
            self.bob_direction = 1
