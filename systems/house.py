"""Sistema di gestione della casa e sporcizia - FASE 10 Refactoring + Phase 7C Intent migration"""

from collections.abc import Callable
import random
from typing import TYPE_CHECKING, Any

from config import DIRT_TICK_REAL_SECONDS, PASSIVE_FRU_CRUST, PASSIVE_FRU_DIRTY
from models import clamp
from models.intents import Intent, IntentType
from models.trait_effects import get_frustration_mult

if TYPE_CHECKING:
    from game_protocol import GameProtocol


class HouseSystem:
    """Gestisce lo stato della casa, sporcizia e frustrazione passiva (FASE 10).

    Responsabilità:
    - Aggiornamento sporcizia tavolo
    - Frustrazione passiva da disordine
    - Accumulo sporcizia finestra
    - Gestione stato casa (clean/dirty/crust)

    PHASE 7C: Migrated to Intent pattern - emits HOUSE_UPDATE_* Intent.
    """

    def __init__(self, game: "GameProtocol") -> None:
        """Inizializza il sistema della casa con riferimento al gioco.

        Args:
            game: Istanza di Game per accesso allo stato globale.
        """
        self.game = game

    def update(self, state: "GameProtocol", dt: float) -> list[Intent]:
        """Aggiorna stato casa (table dirt, window dirt).

        NEW (Phase 7C): Returns Intent instead of mutating state directly.

        Args:
            state: Game state (for reading current house/window state)
            dt: Delta time in real seconds

        Returns:
            List of Intent (HOUSE_UPDATE_TABLE_DIRT, HOUSE_UPDATE_WINDOW_DIRT)
        """
        intents = []

        # 1. Update table dirt and frustration
        table_state = state.house.table_state()

        if table_state != "CLEAN":
            state.house.dirt_tick_timer -= dt

            if state.house.dirt_tick_timer <= 0:
                state.house.dirt_tick_timer = DIRT_TICK_REAL_SECONDS

                # TRAIT EFFECTS: Apply frustration multiplier
                trait_fru_mult = 1.0
                if hasattr(state, "fede") and hasattr(state.fede, "traits"):
                    trait_fru_mult = get_frustration_mult(state.fede.traits)

                if table_state == "CRUST":
                    # Emit Intent for frustration increase
                    popup_msg = None
                    if random.random() < 0.35 and (not state.dialogue.open):
                        popup_msg = "Il tavolo è incrostato. Non è più sporco: è un messaggio"

                    intents.append(
                        Intent(
                            intent_type=IntentType.HOUSE_UPDATE_TABLE_DIRT,
                            payload={
                                "frustrazione_delta": PASSIVE_FRU_CRUST
                                * trait_fru_mult,  # Meticoloso: +50%
                                "popup_msg": popup_msg,
                            },
                            source="house_system",
                            timestamp_game_min=state.time.minutes,
                        )
                    )
                else:  # DIRTY
                    intents.append(
                        Intent(
                            intent_type=IntentType.HOUSE_UPDATE_TABLE_DIRT,
                            payload={
                                "frustrazione_delta": PASSIVE_FRU_DIRTY
                                * trait_fru_mult,  # Meticoloso: +50%
                                "popup_msg": None,
                            },
                            source="house_system",
                            timestamp_game_min=state.time.minutes,
                        )
                    )
        else:
            # Reset timer when clean
            state.house.dirt_tick_timer = DIRT_TICK_REAL_SECONDS

        # 2. Update window dirt (convert dt to game minutes)
        dt_game_minutes = dt * (1.0 / 3.0)  # GAME_MINUTES_PER_REAL_SECOND from config
        dirt_delta = 0.00008 * dt_game_minutes

        intents.append(
            Intent(
                intent_type=IntentType.HOUSE_UPDATE_WINDOW_DIRT,
                payload={"dirt_delta": dirt_delta},
                source="house_system",
                timestamp_game_min=state.time.minutes,
            )
        )

        return intents

    def update_house(self, dt: float) -> None:
        """DEPRECATED: Old method for backward compatibility.

        Will be removed in Phase 7L when all systems use Intent pattern.
        """
        state = self.game.house.table_state()
        if state == "CLEAN":
            self.game.house.dirt_tick_timer = DIRT_TICK_REAL_SECONDS
            return

        self.game.house.dirt_tick_timer -= dt
        if self.game.house.dirt_tick_timer > 0:
            return

        self.game.house.dirt_tick_timer = DIRT_TICK_REAL_SECONDS

        if state == "CRUST":
            self.game.fede.add_frustrazione(PASSIVE_FRU_CRUST)
            if random.random() < 0.35 and (not self.game.dialogue.open):
                self.game.queue_popup(
                    "Federica",
                    [
                        self.game.fede.voice(
                            "Il tavolo è incrostato. Non è più sporco: è un messaggio"
                        )
                    ],
                )
        else:
            self.game.fede.add_frustrazione(PASSIVE_FRU_DIRTY)

    def update_window_dirt(self, dt_game_minutes: float) -> None:
        """DEPRECATED: Old method for backward compatibility.

        Will be removed in Phase 7L when all systems use Intent pattern.
        """
        self.game.window.dirt = clamp(self.game.window.dirt + 0.00008 * dt_game_minutes, 0.0, 1.0)


def update_house(
    house: Any,
    fede: Any,
    dialogue: Any,
    dt: float,
    queue_popup_func: Callable[[str, list[str]], None],
) -> None:
    """Aggiorna lo stato della casa e gestisce la frustrazione passiva dalla sporcizia"""
    state = house.table_state()
    if state == "CLEAN":
        house.dirt_tick_timer = DIRT_TICK_REAL_SECONDS
        return

    house.dirt_tick_timer -= dt
    if house.dirt_tick_timer > 0:
        return

    house.dirt_tick_timer = DIRT_TICK_REAL_SECONDS

    if state == "CRUST":
        fede.add_frustrazione(PASSIVE_FRU_CRUST)
        if random.random() < 0.35 and (not dialogue.open):
            queue_popup_func(
                "Federica",
                [fede.voice("Il tavolo è incrostato. Non è più sporco: è un messaggio")],
            )
    else:
        fede.add_frustrazione(PASSIVE_FRU_DIRTY)
