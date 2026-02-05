"""Sistema di gestione dei bisogni - FASE 9C Refactoring + Phase 7D Intent migration"""

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from config import BATHROOM_RISE_PER_GAME_MIN, HYGIENE_DECAY_PER_GAME_MIN
from models import clamp
from models.intents import Intent, IntentType

if TYPE_CHECKING:
    from game_protocol import GameProtocol


class NeedsSystem:
    """Gestisce l'aggiornamento dei bisogni e la frustrazione associata (FASE 9C).

    Responsabilità:
    - Decadimento igiene nel tempo
    - Aumento bisogno bagno nel tempo
    - Calcolo frustrazione passiva da deficit
    - Gestione picchi critici di frustrazione

    PHASE 7D: Migrated to Intent pattern - emits NEEDS_UPDATE_* Intent.
    """

    def __init__(self, game: "GameProtocol") -> None:
        """Inizializza il sistema dei bisogni con riferimento al gioco.

        Args:
            game: Istanza di Game per accesso allo stato globale.
        """
        self.game = game

    def update(self, state: "GameProtocol", dt: float) -> list[Intent]:
        """Aggiorna i bisogni di Federica.

        NEW (Phase 7D): Returns Intent instead of mutating state directly.

        Args:
            state: Game state
            dt: Delta time in real seconds (will convert to game minutes)

        Returns:
            List of Intent (NEEDS_UPDATE_PASSIVE, NEEDS_CRITICAL_SPIKE)
        """
        intents = []
        dt_game_minutes = dt * (1.0 / 3.0)  # Convert to game minutes

        # Check for disease modifiers
        disease_hunger_mult = 1.0
        disease_sleep_mult = 1.0

        if hasattr(state, "health_system") and hasattr(state, "fede"):
            active_diseases = state.health_system.get_active_diseases(0)  # Player is person_id 0
            if active_diseases:
                # Apply disease effects: +15% hunger, +20% sleep need
                disease_hunger_mult = 1.15
                disease_sleep_mult = 1.20

        # Calculate deltas
        hygiene_delta = -HYGIENE_DECAY_PER_GAME_MIN * dt_game_minutes
        bathroom_delta = BATHROOM_RISE_PER_GAME_MIN * dt_game_minutes

        # Calculate frustration from passive drain
        h = state.fede.needs.hunger_level()
        s = state.fede.needs.sleep_level()
        hy = state.fede.needs.hygiene_level()
        b = state.fede.needs.bathroom_level()
        mod = state._mods()

        hunger_deficit = 1.0 - h
        sleep_deficit = 1.0 - s
        hygiene_deficit = 1.0 - hy
        bathroom_deficit = 1.0 - b

        # Get density stress modifier from social system
        density_modifier = 1.0
        if hasattr(state, "social_system") and state.social_system:
            density_modifier = state.social_system.state.global_frustration_modifier

        # Apply disease multipliers to hunger and sleep deficit
        fru_from_needs = (
            (
                hunger_deficit * 0.003 * disease_hunger_mult
                + sleep_deficit * 0.002 * disease_sleep_mult
                + hygiene_deficit * 0.0015
                + bathroom_deficit * 0.002
            )
            * dt_game_minutes
            * mod["fru_gain"]
            * density_modifier  # DENSITY STRESS: L9 (Convento) increases frustration
        )

        # Emit passive update Intent
        intents.append(
            Intent(
                intent_type=IntentType.NEEDS_UPDATE_PASSIVE,
                payload={
                    "hygiene_delta": hygiene_delta,
                    "bathroom_delta": bathroom_delta,
                    "frustrazione_delta": fru_from_needs,
                },
                source="needs_system",
                timestamp_game_min=state.time.minutes,
            )
        )

        # Check critical needs and emit spikes
        critical_threshold = 0.20

        if h < critical_threshold and not state.rare.seen("rare_hunger_critical"):
            intents.append(
                Intent(
                    intent_type=IntentType.NEEDS_CRITICAL_SPIKE,
                    payload={
                        "need_type": "hunger",
                        "frustrazione": 0.8,
                        "popup_msg": "Muoio di fame. Ho bisogno di mangiare ora.",
                        "rare_flag": "rare_hunger_critical",
                    },
                    source="needs_system",
                )
            )

        if s < critical_threshold and not state.rare.seen("rare_sleep_critical"):
            intents.append(
                Intent(
                    intent_type=IntentType.NEEDS_CRITICAL_SPIKE,
                    payload={
                        "need_type": "sleep",
                        "frustrazione": 1.0,
                        "popup_msg": "Non riesco a stare sveglia. Devo dormire adesso.",
                        "rare_flag": "rare_sleep_critical",
                    },
                    source="needs_system",
                )
            )

        if hy < critical_threshold and not state.rare.seen("rare_hygiene_critical"):
            intents.append(
                Intent(
                    intent_type=IntentType.NEEDS_CRITICAL_SPIKE,
                    payload={
                        "need_type": "hygiene",
                        "frustrazione": 0.6,
                        "popup_msg": "Sono sporchissima. Mi fa schifo stare così.",
                        "rare_flag": "rare_hygiene_critical",
                    },
                    source="needs_system",
                )
            )

        if b < critical_threshold and not state.rare.seen("rare_bathroom_critical"):
            intents.append(
                Intent(
                    intent_type=IntentType.NEEDS_CRITICAL_SPIKE,
                    payload={
                        "need_type": "bathroom",
                        "frustrazione": 0.9,
                        "popup_msg": "Ok, adesso no. Adesso subito",
                        "rare_flag": "rare_bathroom_critical",
                    },
                    source="needs_system",
                )
            )

        return intents

    def update_needs(self, dt_game_minutes: float) -> None:
        """Aggiorna i bisogni di Federica e calcola frustrazione.

        Gestisce:
        - Decadimento igiene (HYGIENE_DECAY_PER_GAME_MIN per minuto)
        - Aumento bisogno bagno (BATHROOM_RISE_PER_GAME_MIN per minuto)
        - Frustrazione passiva da deficit di bisogni
        - Picchi critici di frustrazione (<20% satisfaction)

        Args:
            dt_game_minutes: Delta time in game minutes.
        """
        # Update daily hygiene and bathroom levels
        self.game.fede.needs.hygiene_today = clamp(
            self.game.fede.needs.hygiene_today - HYGIENE_DECAY_PER_GAME_MIN * dt_game_minutes,
            0.0,
            1.0,
        )
        self.game.fede.needs.bathroom_today = clamp(
            self.game.fede.needs.bathroom_today + BATHROOM_RISE_PER_GAME_MIN * dt_game_minutes,
            0.0,
            1.0,
        )

        # Effetti temporanei (delivery "Altro" e simili)
        if hasattr(self.game, "apply_timed_effects"):
            self.game.apply_timed_effects(dt_game_minutes)

        # Get all satisfaction levels
        h = self.game.fede.needs.hunger_level()
        s = self.game.fede.needs.sleep_level()
        hy = self.game.fede.needs.hygiene_level()
        b = self.game.fede.needs.bathroom_level()
        mod = self.game._mods()

        # === OPTION 4: HYBRID (Passive drain + Critical spikes) ===

        # 1. PASSIVE DRAIN: Light frustration from ongoing deficits
        hunger_deficit = 1.0 - h
        sleep_deficit = 1.0 - s
        hygiene_deficit = 1.0 - hy
        bathroom_deficit = 1.0 - b

        fru_from_needs = (
            (
                hunger_deficit * 0.003
                + sleep_deficit * 0.002
                + hygiene_deficit * 0.0015
                + bathroom_deficit * 0.002
            )
            * dt_game_minutes
            * mod["fru_gain"]
        )
        self.game.fede.add_frustrazione(fru_from_needs)

        # 2. CRITICAL SPIKES: When needs drop below 20%
        self._check_critical_needs(h, s, hy, b)

    def _check_critical_needs(
        self, hunger: float, sleep: float, hygiene: float, bathroom: float
    ) -> None:
        """Controlla se qualche bisogno è critico e aggiunge frustrazione.

        Args:
            hunger: Livello di fame (0-1)
            sleep: Livello di sonno (0-1)
            hygiene: Livello di igiene (0-1)
            bathroom: Livello bisogno bagno (0-1)
        """
        critical_threshold = 0.20

        # Hunger critical
        if hunger < critical_threshold and not self.game.rare.seen("rare_hunger_critical"):
            self.game.rare.mark("rare_hunger_critical")
            self.game.fede.add_frustrazione(0.8)
            self.game.queue_popup(
                "Federica",
                [self.game.fede.voice("Muoio di fame. Ho bisogno di mangiare ora.")],
            )

        # Sleep critical
        if sleep < critical_threshold and not self.game.rare.seen("rare_sleep_critical"):
            self.game.rare.mark("rare_sleep_critical")
            self.game.fede.add_frustrazione(1.0)
            self.game.queue_popup(
                "Federica",
                [self.game.fede.voice("Non riesco a stare sveglia. Devo dormire adesso.")],
            )

        # Hygiene critical
        if hygiene < critical_threshold and not self.game.rare.seen("rare_hygiene_critical"):
            self.game.rare.mark("rare_hygiene_critical")
            self.game.fede.add_frustrazione(0.6)
            self.game.queue_popup(
                "Federica",
                [self.game.fede.voice("Sono sporchissima. Mi fa schifo stare così.")],
            )

        # Bathroom critical
        if bathroom < critical_threshold and not self.game.rare.seen("rare_bathroom_critical"):
            self.game.rare.mark("rare_bathroom_critical")
            self.game.fede.add_frustrazione(0.9)
            self.game.queue_popup(
                "Federica", [self.game.fede.voice("Ok, adesso no. Adesso subito")]
            )


def update_needs(
    fede: Any,
    rare: Any,
    dt_game_minutes: float,
    mods: dict,
    queue_popup_func: Callable[[str, list[str]], None],
) -> None:
    """Aggiorna i bisogni del personaggio e gestisce le reazioni critiche"""
    fede.needs.hygiene_today = clamp(
        fede.needs.hygiene_today - HYGIENE_DECAY_PER_GAME_MIN * dt_game_minutes,
        0.0,
        1.0,
    )
    fede.needs.bathroom_today = clamp(
        fede.needs.bathroom_today + BATHROOM_RISE_PER_GAME_MIN * dt_game_minutes,
        0.0,
        1.0,
    )

    # Get all satisfaction levels
    h = fede.needs.hunger_level()
    s = fede.needs.sleep_level()
    hy = fede.needs.hygiene_level()
    b = fede.needs.bathroom_level()

    # === OPTION 4: HYBRID (Passive drain + Critical spikes) ===

    # 1. PASSIVE DRAIN: Light frustration from ongoing deficits
    hunger_deficit = 1.0 - h
    sleep_deficit = 1.0 - s
    hygiene_deficit = 1.0 - hy
    bathroom_deficit = 1.0 - b

    # Get density stress modifier if available (legacy compatibility)
    density_modifier = 1.0
    # Note: This is the standalone function, no access to game.social_system
    # Density stress only active in the class-based NeedsSystem.update()

    fru_from_needs = (
        (
            hunger_deficit * 0.003
            + sleep_deficit * 0.002
            + hygiene_deficit * 0.0015
            + bathroom_deficit * 0.002
        )
        * dt_game_minutes
        * mods["fru_gain"]
        * density_modifier  # DENSITY STRESS: Applied in class-based system
    )
    fede.add_frustrazione(fru_from_needs)

    # 2. CRITICAL SPIKES: When needs drop below 20%
    critical_threshold = 0.20

    # Hunger critical
    if h < critical_threshold and not rare.seen("rare_hunger_critical"):
        rare.mark("rare_hunger_critical")
        fede.add_frustrazione(0.8)
        queue_popup_func("Federica", [fede.voice("Muoio di fame. Ho bisogno di mangiare ora.")])

    # Sleep critical
    if s < critical_threshold and not rare.seen("rare_sleep_critical"):
        rare.mark("rare_sleep_critical")
        fede.add_frustrazione(1.0)
        queue_popup_func(
            "Federica",
            [fede.voice("Non riesco a stare sveglia. Devo dormire adesso.")],
        )

    # Hygiene critical
    if hy < critical_threshold and not rare.seen("rare_hygiene_critical"):
        rare.mark("rare_hygiene_critical")
        fede.add_frustrazione(0.6)
        queue_popup_func("Federica", [fede.voice("Sono sporchissima. Mi fa schifo stare così.")])

    # Bathroom critical
    if b < critical_threshold and not rare.seen("rare_bathroom_critical"):
        rare.mark("rare_bathroom_critical")
        fede.add_frustrazione(0.9)
        queue_popup_func("Federica", [fede.voice("Ok, adesso no. Adesso subito")])
