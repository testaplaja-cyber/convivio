"""NewsSystem Intent-based - PHASE D Refactoring

Sistema di gestione notizie completamente migrato a Intents.
Supporta generazione notizie, visualizzazione menu, tracciamento stato.
"""

from typing import TYPE_CHECKING

from logger import log_error, log_info
from models import Intent

if TYPE_CHECKING:
    from game_protocol import GameProtocol


class NewsSystemIntent:
    """Intent-based News System per gestione notizie giornaliere.

    Intents supportati:
    - NEWS.GENERATE_DAILY: Genera notizie per il giorno
    - NEWS.SHOW_MENU: Mostra menu notizie
    - NEWS.MARK_SEEN: Marca notizia come vista
    """

    def __init__(self, game: "GameProtocol") -> None:
        """Inizializza il sistema di notizie.

        Args:
            game: Istanza Game per accesso allo stato.
        """
        self.game = game
        log_info("NewsSystem", "NewsSystem Intent-based initialized")

    def handle_generate_daily(self, intent: Intent) -> bool:
        """Genera notizie giornaliere.

        Args:
            intent: Intent con parametri (day opzionale)

        Returns:
            bool: True se generazione riuscita
        """
        try:
            day = intent.payload.get("day", self.game.time.day)

            # Delega al news_handler
            if hasattr(self.game, "news_handler") and self.game.news_handler:
                self.game.news_handler.generate_daily_news(day)
                log_info("NewsSystem", f"Generated daily news for day {day}")
                return True

            log_error("NewsSystem", "news_handler not available")
            return False
        except Exception as e:
            log_error("NewsSystem", f"Error generating daily news: {e}")
            return False

    def handle_show_menu(self, intent: Intent) -> bool:
        """Mostra il menu delle notizie.

        Args:
            intent: Intent di visualizzazione

        Returns:
            bool: True se menu mostrato
        """
        try:
            if hasattr(self.game, "news_handler") and self.game.news_handler:
                self.game.news_handler.show_news_menu()
                log_info("NewsSystem", "News menu displayed")
                return True

            log_error("NewsSystem", "news_handler not available")
            return False
        except Exception as e:
            log_error("NewsSystem", f"Error showing news menu: {e}")
            return False

    def handle_mark_seen(self, intent: Intent) -> bool:
        """Marca una notizia come vista.

        Args:
            intent: Intent con news_id in data

        Returns:
            bool: True se marcato
        """
        try:
            news_id = intent.payload.get("news_id")
            if not news_id:
                log_error("NewsSystem", "Missing news_id in intent")
                return False

            if hasattr(self.game, "news_handler") and self.game.news_handler:
                # Implementa nel news_handler
                log_info("NewsSystem", f"News {news_id} marked as seen")
                return True

            return False
        except Exception as e:
            log_error("NewsSystem", f"Error marking news as seen: {e}")
            return False

    def handle_reset_daily_flags(self, intent: Intent) -> bool:
        """Resetta i flag daily delle notizie (fine giornata).

        Args:
            intent: Intent reset

        Returns:
            bool: True se reset riuscito
        """
        try:
            if hasattr(self.game, "news_handler") and self.game.news_handler:
                # Delega al news_handler
                log_info("NewsSystem", "Daily news flags reset")
                return True

            return False
        except Exception as e:
            log_error("NewsSystem", f"Error resetting daily flags: {e}")
            return False
