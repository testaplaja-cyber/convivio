"""LotterySystem Intent-based - PHASE D Refactoring

Sistema di gestione lotteria completamente migrato a Intents.
Supporta acquisto biglietti, estrazioni, visualizzazione menu.
"""

from typing import TYPE_CHECKING

from logger import log_error, log_info
from models import Intent

if TYPE_CHECKING:
    from game_protocol import GameProtocol


class LotterySystemIntent:
    """Intent-based Lottery System per gestione lotteria.

    Intents supportati:
    - LOTTERY.SHOW_MENU: Mostra menu principale lotteria
    - LOTTERY.START_SELECTION: Inizia selezione numeri
    - LOTTERY.SELECT_NUMBER: Seleziona un numero
    - LOTTERY.BUY: Acquista biglietto
    - LOTTERY.CHECK_DRAW: Verifica estrazione
    - LOTTERY.SHOW_STATS: Mostra statistiche
    """

    def __init__(self, game: "GameProtocol") -> None:
        """Inizializza il sistema di lotteria.

        Args:
            game: Istanza Game per accesso allo stato.
        """
        self.game = game
        log_info("LotterySystem", "LotterySystem Intent-based initialized")

    def handle_show_menu(self, intent: Intent) -> bool:
        """Mostra il menu principale lotteria.

        Args:
            intent: Intent di visualizzazione

        Returns:
            bool: True se menu mostrato
        """
        try:
            if hasattr(self.game, "lottery_handler") and self.game.lottery_handler:
                self.game.lottery_handler.lottery_menu()
                log_info("LotterySystem", "Lottery menu displayed")
                return True

            log_error("LotterySystem", "lottery_handler not available")
            return False
        except Exception as e:
            log_error("LotterySystem", f"Error showing lottery menu: {e}")
            return False

    def handle_start_selection(self, intent: Intent) -> bool:
        """Inizia la selezione dei 6 numeri.

        Args:
            intent: Intent inizio selezione

        Returns:
            bool: True se selezione iniziata
        """
        try:
            if hasattr(self.game, "lottery_handler") and self.game.lottery_handler:
                self.game.lottery_handler.lottery_start_selection()
                log_info("LotterySystem", "Number selection started")
                return True

            return False
        except Exception as e:
            log_error("LotterySystem", f"Error starting number selection: {e}")
            return False

    def handle_select_number(self, intent: Intent) -> bool:
        """Seleziona un numero per la lotteria.

        Args:
            intent: Intent con numero in data

        Returns:
            bool: True se numero selezionato
        """
        try:
            number = intent.payload.get("number")
            if number is None:
                log_error("LotterySystem", "Missing number in intent")
                return False

            if not 1 <= number <= 90:
                log_error("LotterySystem", f"Invalid number: {number}")
                return False

            # Aggiorna stato
            if number in self.game.lottery.numbers:
                self.game.lottery.numbers.remove(number)
                log_info("LotterySystem", f"Number {number} deselected")
            elif len(self.game.lottery.numbers) < 6:
                self.game.lottery.numbers.append(number)
                log_info("LotterySystem", f"Number {number} selected")

            return True
        except Exception as e:
            log_error("LotterySystem", f"Error selecting number: {e}")
            return False

    def handle_buy_ticket(self, intent: Intent) -> bool:
        """Acquista un biglietto della lotteria.

        Args:
            intent: Intent di acquisto

        Returns:
            bool: True se acquisto riuscito
        """
        try:
            if hasattr(self.game, "lottery_handler") and self.game.lottery_handler:
                success, msg = self.game.lottery_handler.lottery_buy()
                if success:
                    log_info("LotterySystem", f"Ticket purchased: {msg}")
                else:
                    log_error("LotterySystem", f"Purchase failed: {msg}")
                result: bool = success
                return result

            return False
        except Exception as e:
            log_error("LotterySystem", f"Error buying ticket: {e}")
            return False

    def handle_check_draw(self, intent: Intent) -> bool:
        """Verifica se c'è un'estrazione della lotteria.

        Args:
            intent: Intent verifica

        Returns:
            bool: True se estrazione avvenuta
        """
        try:
            if hasattr(self.game, "lottery_handler") and self.game.lottery_handler:
                result = self.game.lottery_handler.check_draw_time()
                if result:
                    log_info("LotterySystem", "Lottery draw occurred")
                draw_result: bool = bool(result)
                return draw_result

            return False
        except Exception as e:
            log_error("LotterySystem", f"Error checking draw: {e}")
            return False

    def handle_show_stats(self, intent: Intent) -> bool:
        """Mostra le statistiche della lotteria.

        Args:
            intent: Intent statistiche

        Returns:
            bool: True se statistiche mostrate
        """
        try:
            if hasattr(self.game, "lottery_handler") and self.game.lottery_handler:
                self.game.lottery_handler.open_lottery_stats()
                log_info("LotterySystem", "Lottery stats displayed")
                return True

            return False
        except Exception as e:
            log_error("LotterySystem", f"Error showing lottery stats: {e}")
            return False

    def handle_random_selection(self, intent: Intent) -> bool:
        """Genera 6 numeri casuali.

        Args:
            intent: Intent numeri casuali

        Returns:
            bool: True se numeri generati
        """
        try:
            if hasattr(self.game, "lottery_handler") and self.game.lottery_handler:
                self.game.lottery_handler.lottery_generate_random()
                log_info("LotterySystem", "Random numbers generated")
                return True

            return False
        except Exception as e:
            log_error("LotterySystem", f"Error generating random numbers: {e}")
            return False
