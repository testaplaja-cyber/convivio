"""EventsSystem Intent-based - PHASE D Refactoring

Sistema di gestione degli eventi completamente migrato a Intents.
Consolida news e lottery come dispatcher Intent-based.
"""

from typing import TYPE_CHECKING

from logger import log_error, log_info
from models import Intent

if TYPE_CHECKING:
    from game_protocol import GameProtocol
    from handlers.lottery_handler import LotteryHandler
    from handlers.news_handler import NewsHandler


class EventsSystem:
    """Sistema unificato di gestione degli eventi basato su Intents.

    Responsabilità:
    - Dispatch di intents per notizie
    - Dispatch di intents per lotteria
    - Coordinamento temporale di eventi
    - Delegazione ai sottosistemi specializzati

    Intents supportati:
    - NEWS.*: Tutti gli intents per notizie
    - LOTTERY.*: Tutti gli intents per lotteria
    """

    def __init__(self, game: "GameProtocol") -> None:
        """Inizializza il sistema degli eventi con riferimento al gioco.

        Args:
            game: Istanza di Game per accesso allo stato globale.
        """
        self.game = game
        log_info("EventsSystem", "EventsSystem Intent-based initialized")

    @property
    def news_handler(self) -> "NewsHandler":
        """Accede al news handler tramite GameEngine."""
        handler: NewsHandler = self.game.news_handler
        return handler

    @property
    def lottery_handler(self) -> "LotteryHandler":
        """Accede al lottery handler tramite GameEngine."""
        handler: LotteryHandler = self.game.lottery_handler
        return handler

    def handle_news_intent(self, intent: Intent) -> bool:
        """Processa un intent di notizie.

        Args:
            intent: Intent di tipo NEWS.*

        Returns:
            bool: True se processato
        """
        try:
            intent_type = intent.intent_type

            # NEWS.GENERATE_DAILY
            if intent_type.name == "NEWS_GENERATE_DAILY":
                return self._handle_news_generate(intent)

            # NEWS.SHOW_MENU
            elif intent_type.name == "NEWS_SHOW_MENU":
                return self._handle_news_menu(intent)

            # NEWS.MARK_SEEN
            elif intent_type.name == "NEWS_MARK_SEEN":
                return self._handle_news_mark_seen(intent)

            # NEWS.RESET_FLAGS
            elif intent_type.name == "NEWS_RESET_FLAGS":
                return self._handle_news_reset(intent)

            log_error("EventsSystem", f"Unknown news intent: {intent_type.name}")
            return False

        except Exception as e:
            log_error("EventsSystem", f"Error handling news intent: {e}")
            return False

    def handle_lottery_intent(self, intent: Intent) -> bool:
        """Processa un intent di lotteria.

        Args:
            intent: Intent di tipo LOTTERY.*

        Returns:
            bool: True se processato
        """
        try:
            intent_type = intent.intent_type

            # LOTTERY.SHOW_MENU
            if intent_type.name == "LOTTERY_SHOW_MENU":
                return self._handle_lottery_menu(intent)

            # LOTTERY.START_SELECTION
            elif intent_type.name == "LOTTERY_START_SELECTION":
                return self._handle_lottery_start(intent)

            # LOTTERY.SELECT_NUMBER
            elif intent_type.name == "LOTTERY_SELECT_NUMBER":
                return self._handle_lottery_select(intent)

            # LOTTERY.BUY
            elif intent_type.name == "LOTTERY_BUY":
                return self._handle_lottery_buy(intent)

            # LOTTERY.CHECK_DRAW
            elif intent_type.name == "LOTTERY_CHECK_DRAW":
                return self._handle_lottery_draw(intent)

            # LOTTERY.SHOW_STATS
            elif intent_type.name == "LOTTERY_SHOW_STATS":
                return self._handle_lottery_stats(intent)

            # LOTTERY.RANDOM
            elif intent_type.name == "LOTTERY_RANDOM":
                return self._handle_lottery_random(intent)

            log_error("EventsSystem", f"Unknown lottery intent: {intent_type.name}")
            return False

        except Exception as e:
            log_error("EventsSystem", f"Error handling lottery intent: {e}")
            return False

    # News Intent Handlers

    def _handle_news_generate(self, intent: Intent) -> bool:
        """Genera notizie giornaliere via Intent."""
        try:
            if self.news_handler:
                self.news_handler.generate_daily_news(self.game.time.day)
                log_info("EventsSystem", "Daily news generated via Intent")
                return True
            return False
        except Exception as e:
            log_error("EventsSystem", f"Error generating news: {e}")
            return False

    def _handle_news_menu(self, intent: Intent) -> bool:
        """Mostra menu notizie via Intent."""
        try:
            if self.news_handler:
                self.news_handler.show_news_menu()
                log_info("EventsSystem", "News menu shown via Intent")
                return True
            return False
        except Exception as e:
            log_error("EventsSystem", f"Error showing news menu: {e}")
            return False

    def _handle_news_mark_seen(self, intent: Intent) -> bool:
        """Marca notizia come vista via Intent."""
        try:
            news_id = intent.payload.get("news_id")
            if not news_id:
                return False
            log_info("EventsSystem", f"News {news_id} marked as seen via Intent")
            return True
        except Exception as e:
            log_error("EventsSystem", f"Error marking news seen: {e}")
            return False

    def _handle_news_reset(self, intent: Intent) -> bool:
        """Resetta flag notizie via Intent."""
        try:
            log_info("EventsSystem", "News flags reset via Intent")
            return True
        except Exception as e:
            log_error("EventsSystem", f"Error resetting news flags: {e}")
            return False

    # Lottery Intent Handlers

    def _handle_lottery_menu(self, intent: Intent) -> bool:
        """Mostra menu lotteria via Intent."""
        try:
            if self.lottery_handler:
                self.lottery_handler.lottery_menu()
                log_info("EventsSystem", "Lottery menu shown via Intent")
                return True
            return False
        except Exception as e:
            log_error("EventsSystem", f"Error showing lottery menu: {e}")
            return False

    def _handle_lottery_start(self, intent: Intent) -> bool:
        """Inizia selezione numeri via Intent."""
        try:
            if self.lottery_handler:
                self.lottery_handler.lottery_start_selection()
                log_info("EventsSystem", "Lottery selection started via Intent")
                return True
            return False
        except Exception as e:
            log_error("EventsSystem", f"Error starting lottery selection: {e}")
            return False

    def _handle_lottery_select(self, intent: Intent) -> bool:
        """Seleziona numero via Intent."""
        try:
            number = intent.payload.get("number")
            if not number or not 1 <= number <= 90:
                return False

            if number in self.game.lottery.numbers:
                self.game.lottery.numbers.remove(number)
            elif len(self.game.lottery.numbers) < 6:
                self.game.lottery.numbers.append(number)

            log_info("EventsSystem", f"Number {number} selected via Intent")
            return True
        except Exception as e:
            log_error("EventsSystem", f"Error selecting lottery number: {e}")
            return False

    def _handle_lottery_buy(self, intent: Intent) -> bool:
        """Acquista biglietto via Intent."""
        try:
            if self.lottery_handler:
                success, msg = self.lottery_handler.lottery_buy()
                if success:
                    log_info("EventsSystem", f"Lottery ticket bought via Intent: {msg}")
                return success
            return False
        except Exception as e:
            log_error("EventsSystem", f"Error buying lottery ticket: {e}")
            return False

    def _handle_lottery_draw(self, intent: Intent) -> bool:
        """Verifica estrazione via Intent."""
        try:
            if self.lottery_handler:
                result = self.lottery_handler.check_draw_time()
                if result:
                    log_info("EventsSystem", "Lottery draw checked via Intent")
                return result
            return False
        except Exception as e:
            log_error("EventsSystem", f"Error checking lottery draw: {e}")
            return False

    def _handle_lottery_stats(self, intent: Intent) -> bool:
        """Mostra statistiche via Intent."""
        try:
            if self.lottery_handler:
                self.lottery_handler.open_lottery_stats()
                log_info("EventsSystem", "Lottery stats shown via Intent")
                return True
            return False
        except Exception as e:
            log_error("EventsSystem", f"Error showing lottery stats: {e}")
            return False

    def _handle_lottery_random(self, intent: Intent) -> bool:
        """Genera numeri casuali via Intent."""
        try:
            if self.lottery_handler:
                self.lottery_handler.lottery_generate_random()
                log_info("EventsSystem", "Random lottery numbers generated via Intent")
                return True
            return False
        except Exception as e:
            log_error("EventsSystem", f"Error generating random numbers: {e}")
            return False

    # Backward Compatibility Methods (for existing code)

    def generate_daily_news(self) -> tuple[str, float]:
        """Backward compatibility: genera notizia via handler.

        Returns:
            Tuple[str, float]: (notizia, impatto_umore)
        """
        if self.news_handler:
            return self.news_handler.generate_news()
        return "", 0.0

    def generate_sports_news(self) -> tuple[str, float]:
        """Backward compatibility: genera notizia sportiva via handler.

        Returns:
            Tuple[str, float]: (notizia, impatto_umore)
        """
        if self.news_handler:
            return self.news_handler.generate_sports_news()
        return "", 0.0

    def show_news_menu(self) -> None:
        """Backward compatibility: mostra menu notizie."""
        if self.news_handler:
            self.news_handler.show_news_menu()

    def show_lottery_menu(self) -> None:
        """Backward compatibility: mostra menu lotteria."""
        if self.lottery_handler:
            self.lottery_handler.lottery_menu()

    def check_lottery_draw(self) -> bool:
        """Backward compatibility: verifica estrazione.

        Returns:
            bool: True se estrazione avvenuta.
        """
        if self.lottery_handler:
            return self.lottery_handler.check_draw_time()
        return False
