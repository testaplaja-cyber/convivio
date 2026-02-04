"""Sistema di gestione del meteo - FASE 11 Refactoring + Phase 7B Intent migration"""

import logging
import random
from typing import TYPE_CHECKING

logger = logging.getLogger(__name__)

from config import WEATHER_CHANGE_MAX_GAME_MIN, WEATHER_CHANGE_MIN_GAME_MIN
from models.intents import Intent, IntentType
from utils import weighted_choice

if TYPE_CHECKING:
    from game_protocol import GameProtocol


class WeatherSystem:
    """Gestisce il sistema meteorologico e i cambi di clima.

    Responsabilità:
    - Aggiornamento dello stato del meteo
    - Generazione di eventi meteo casuali (clear, rain, wind, storm, hail)
    - Gestione timing dei cambi meteo

    PHASE 7B: Migrated to Intent pattern - emits WEATHER_CHANGE Intent.
    """

    def __init__(self, game: "GameProtocol") -> None:
        """Inizializza il sistema meteo con riferimento al gioco.

        Args:
            game: Istanza di Game per accesso allo stato globale.
        """
        self.game = game

    def update(self, state: "GameProtocol", dt: float) -> list[Intent]:
        """Aggiorna il meteo in base al tempo di gioco.

        NEW (Phase 7B): Returns Intent instead of mutating state directly.

        Genera nuovi eventi meteo con distribuzione probabilistica:
        - clear: 52%
        - rain: 20%
        - wind: 18%
        - storm: 8%
        - hail: 2%

        Args:
            state: Game state (for reading current time/weather)
            dt: Delta time (unused, weather changes by game time)

        Returns:
            List of Intent (WEATHER_CHANGE if time to change weather)
        """
        # Check if it's time to change weather
        if state.time.minutes < state.weather.next_change_game_min:
            return []  # No change needed

        # Calculate next change time
        next_change_min = state.time.minutes + random.uniform(
            WEATHER_CHANGE_MIN_GAME_MIN, WEATHER_CHANGE_MAX_GAME_MIN
        )

        # Pick new weather
        new_weather = weighted_choice(
            [
                (0.52, "clear"),
                (0.20, "rain"),
                (0.18, "wind"),
                (0.08, "storm"),
                (0.02, "hail"),
            ]
        )

        # Emit Intent instead of mutating state
        return [
            Intent(
                intent_type=IntentType.WEATHER_CHANGE,
                payload={
                    "new_weather": new_weather,
                    "next_change_min": next_change_min,
                },
                source="weather_system",
                timestamp_game_min=state.time.minutes,
            )
        ]

    # DEPRECATED: update_weather() - Removed Phase 7M Cleanup
    # Use update(state, dt) instead

    def update_weather(self) -> None:
        """Compatibility wrapper for legacy code/tests.

        Calls the modern `update(state, dt)` and, if an Intent is produced,
        applies it immediately to `self.game.weather` to preserve the
        previous side-effecting behaviour expected by older tests.
        """
        if not hasattr(self, "game") or self.game is None:
            return

        intents = self.update(self.game, dt=0.0)
        if not intents:
            return

        # Apply first WEATHER_CHANGE intent immediately for backward compat
        for intent in intents:
            if intent.intent_type == IntentType.WEATHER_CHANGE:
                payload = intent.payload
                new_weather = payload.get("new_weather")
                next_change = payload.get("next_change_min")
                # Mutate game weather state directly for compatibility
                if hasattr(self.game, "weather"):
                    try:
                        if isinstance(new_weather, str):
                            self.game.weather.kind = new_weather
                        if isinstance(next_change, (int, float)):
                            self.game.weather.next_change_game_min = float(next_change)
                    except Exception as e2:
                        try:
                            logger.exception(
                                "Failed to apply weather change %s: %s",
                                new_weather,
                                e2,
                                exc_info=True,
                            )
                        except Exception as e3:
                            logger.debug(
                                "Fallback logging failed for weather change: %s", e3, exc_info=True
                            )
                break
