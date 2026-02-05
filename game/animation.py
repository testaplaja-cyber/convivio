"""Animation mixin for Game class."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from game_protocol import GameProtocol


class AnimationMixin:
    """Animation helpers for player character.

    Note: Implementer (Game class) must conform to GameProtocol for proper typing.
    """

    def _update_animation(self, dt: float) -> None:
        """Update character animation state.

        Handles idle bobbing animation when not in dialogue.

        Args:
            dt: Delta time in real seconds.
        """
        game = cast("GameProtocol", self)
        fede = game.fede
        fede.animation_timer += dt

        # Determina automaticamente lo stato basato su cosa sta facendo
        if game.dialogue.open:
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
        game = cast("GameProtocol", self)
        fede = game.fede

        # NOTE: Bobbing animation uses sinusoidal movement for smooth visual effect
        # Frequency and amplitude configurable via UI constants (CHAR_BOB_*)
        bobbing_freq = game.CHAR_BOB_FREQUENCY  # Hz (from UI constants)
        amplitude = game.CHAR_BOB_AMPLITUDE  # pixels (from UI constants)
        fede.animation_timer = fede.animation_timer % (1.0 / bobbing_freq)

        # Sinusoide per movimento fluido
        progress = fede.animation_timer * bobbing_freq * 2 * __import__("math").pi
        fede.bob_offset = amplitude * __import__("math").sin(progress)
