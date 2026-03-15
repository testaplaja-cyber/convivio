"""Game event and dialogue models."""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Choice:
    """Una scelta di dialogo."""

    label: str
    action: str
    data: Any = None
    disabled: bool = False
    reason: str = ""


@dataclass
class Dialogue:
    """Stato del dialogo UI."""

    open: bool = False
    title: str = ""
    lines: list[str] = field(default_factory=list)
    choices: list[Choice] = field(default_factory=list)
    sel: int = 0
    alpha: int = 255  # For fade in/out animations (0..255)
    fade_timer: float = 0.0  # Timer per fade animation

    def show(self, title: str, lines: list[str], choices: list[Choice]) -> None:
        """Mostra un dialogo senza fade-in animation."""
        self.open = True
        self.title = title
        self.lines = list(lines)
        self.choices = list(choices)
        self.sel = 0
        self.alpha = 255  # Start fully visible (no fade)
        self.fade_timer = 0.0

    def close(self) -> None:
        """Chiudi il dialogo con fade-out animation."""
        self.open = False
        self.alpha = 0


@dataclass
class DeliveryState:
    """Stato di una consegna di cibo."""

    active: bool = False
    food: str | None = None
    hot: bool = False
    nutrition: float = 0.0
    cost: float = 0.0

    quality: int = 1
    ordered_at_real: float = 0.0
    eta_real: float = 0.0
    ordered_at_game_min: float = 0.0
    eta_game_min: float = 0.0

    arrived: bool = False
    arrived_at_real: float = 0.0
    arrived_at_game_min: float = 0.0

    picked_up: bool = False
    lost: bool = False

    owner: str | None = None  # Owner name for this delivery (None = player)
    is_spesa: bool = False  # True if this is a grocery delivery (spesa), False if food delivery
    spesa_items: list[tuple[str, int]] = field(default_factory=list)
    spesa_current_index: int = 0
    spesa_wrong_placements: dict[str, int] = field(default_factory=dict)

    def reset(self) -> None:
        """Reset della consegna."""
        # Preserve owner when resetting (so deliveries created for NPCs keep owner)
        owner = getattr(self, "owner", None)
        self.__dict__.update(DeliveryState().__dict__)
        self.owner = owner


@dataclass
class EventContext:
    """Contesto per gli eventi di gioco."""

    fede: Any  # Federica type, avoid circular import
    time: Any  # TimeState type
    house: Any  # HouseState type
    delivery: DeliveryState
    real_elapsed: float


@dataclass
class GameEvent:
    """Evento di gioco con condizioni e scelte."""

    id_base: str
    variant: str
    category: str
    weight_day: float
    weight_night: float
    title: str
    lines: Callable[[EventContext], list[str]]
    choices: Callable[[EventContext], list[Choice]]
    on_open: Callable[[EventContext], None] = field(default_factory=lambda: lambda ctx: None)
