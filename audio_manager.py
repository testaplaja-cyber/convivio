"""Audio Manager per CONVIVIO - Gestisce suoni e feedback uditivi."""

import logging
from pathlib import Path

import pygame

logger = logging.getLogger(__name__)


class AudioManager:
    """Gestisce riproduzione suoni del gioco."""

    def __init__(self, enabled: bool = True):
        """Inizializza il manager audio.

        Args:
            enabled: Se False, disabilita tutti i suoni (utile per testing).
        """
        self.enabled = enabled
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self.master_volume = 1.0
        self.sfx_volume = 0.7
        self.music_volume = 0.5

        if self.enabled:
            try:
                pygame.mixer.init()
            except Exception as e:
                logger.exception("Audio initialization failed: %s", e, exc_info=True)
                self.enabled = False

    def load_sound(self, name: str, filepath: str) -> bool:
        """Carica un file audio.

        Args:
            name: Identificatore univoco del suono
            filepath: Path al file audio

        Returns:
            True se caricamento riuscito, False altrimenti.
        """
        if not self.enabled:
            return False

        try:
            path = Path(filepath)
            if not path.exists():
                logger.warning("Audio file not found: %s", filepath)
                return False

            sound = pygame.mixer.Sound(str(path))
            self.sounds[name] = sound
            return True
        except Exception as e:
            logger.exception("Failed to load audio %s: %s", name, e, exc_info=True)
            return False

    def play(self, name: str, volume: float | None = None) -> None:
        """Riproduce un suono.

        Args:
            name: Identificatore del suono
            volume: Volume override (0.0-1.0), usa sfx_volume se None
        """
        if not self.enabled or name not in self.sounds:
            return

        try:
            sound = self.sounds[name]
            vol = volume if volume is not None else self.sfx_volume
            vol = vol * self.master_volume
            sound.set_volume(max(0.0, min(1.0, vol)))
            sound.play()
        except Exception as e:
            logger.exception("Error playing sound %s: %s", name, e, exc_info=True)

    def stop_all(self) -> None:
        """Ferma tutti i suoni in riproduzione."""
        if self.enabled:
            pygame.mixer.stop()

    def set_master_volume(self, volume: float) -> None:
        """Imposta volume master (0.0-1.0)."""
        self.master_volume = max(0.0, min(1.0, volume))

    def set_sfx_volume(self, volume: float) -> None:
        """Imposta volume effetti sonori (0.0-1.0)."""
        self.sfx_volume = max(0.0, min(1.0, volume))

    def set_music_volume(self, volume: float) -> None:
        """Imposta volume musica (0.0-1.0)."""
        self.music_volume = max(0.0, min(1.0, volume))


# Suoni predefiniti (da aggiungere in assets/)
SOUND_DEFINITIONS = {
    "menu_open": "assets/sfx_menu_open.wav",  # UI: apertura menu
    "menu_close": "assets/sfx_menu_close.wav",  # UI: chiusura menu
    "menu_select": "assets/sfx_menu_select.wav",  # UI: selezione opzione
    "save_game": "assets/sfx_save.wav",  # Salvataggio gioco
    "eat_food": "assets/sfx_eat.wav",  # Mangiare cibo
    "drink": "assets/sfx_drink.wav",  # Bere
    "cooking_done": "assets/sfx_cooking_done.wav",  # Fine cottura
    "money_gain": "assets/sfx_money_gain.wav",  # Guadagno denaro
    "money_loss": "assets/sfx_money_loss.wav",  # Perdita denaro
    "interact_object": "assets/sfx_interact.wav",  # Interazione oggetti
    "unlock_achievement": "assets/sfx_achievement.wav",  # Achievement
    "error": "assets/sfx_error.wav",  # Errore/azione non disponibile
}
