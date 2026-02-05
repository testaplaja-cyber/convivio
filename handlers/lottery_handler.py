"""Handler per la gestione della lotteria nel gioco"""

import logging
import random
from typing import TYPE_CHECKING, TypedDict, cast

logger = logging.getLogger(__name__)

from config import DAYS, LOTTERY_DRAW_DAYS, LOTTERY_DRAW_HOUR, LOTTERY_TICKET_COST, LOTTERY_WINNINGS
from utils import hour_of

if TYPE_CHECKING:
    from game_protocol import GameProtocol as GameType
    from models.game_state import NPCTicket


class ScratchGame(TypedDict):
    label: str
    cost: float
    tiers: dict[int, float]


class LotteryHandler:
    """Gestisce tutte le operazioni relative alla lotteria"""

    def __init__(self, game: "GameType") -> None:
        self.game = game

        # Gratta e Vinci (premi > costo)
        self._scratch_games: dict[str, ScratchGame] = {
            "miliardario": {
                "label": "Il Miliardario",
                "cost": 5.0,
                "tiers": {
                    500000: 6000000,
                    300000: 6000000,
                    100000: 6000000,
                    10000: 333333,
                    1000: 8000,
                    500: 3000,
                    200: 2400,
                    100: 150,
                    50: 75,
                    20: 30,
                    15: 30,
                    10: 15,
                },
            },
            "miliardario_maxi": {
                "label": "Il Miliardario Maxi",
                "cost": 20.0,
                "tiers": {
                    5000000: 9360000,
                    2000000: 9360000,
                    100000: 9360000,
                    50000: 936000,
                    10000: 176604,
                    1000: 2340,
                    500: 520,
                    200: 234,
                    100: 62.4,
                    50: 31.2,
                    40: 31.2,
                    20: 15.6,
                },
            },
            "turista": {
                "label": "Turista per Sempre",
                "cost": 5.0,
                "tiers": {
                    1936849: 4560000,
                    50000: 2280000,
                    10000: 570000,
                    5000: 268235,
                    1000: 15000,
                    500: 17143,
                    200: 941,
                    100: 421,
                    50: 139,
                    20: 60,
                    15: 46,
                    10: 11,
                },
            },
            "100x": {
                "label": "Nuovo 100X",
                "cost": 20.0,
                "tiers": {
                    5000000: 10080000,
                    1000000: 10080000,
                    500000: 10080000,
                    100000: 3360000,
                    50000: 1680000,
                    10000: 288000,
                    5000: 112000,
                    1000: 1400,
                    500: 560,
                    200: 224,
                    100: 56,
                    50: 28,
                    20: 14,
                },
            },
            "turbo_cash": {
                "label": "Turbo Cash",
                "cost": 10.0,
                "tiers": {
                    2000000: 8880000,
                    200000: 8880000,
                    50000: 1110000,
                    10000: 888000,
                    5000: 444000,
                    1000: 5550,
                    500: 2220,
                    200: 2018,
                    100: 100,
                    50: 50,
                    40: 50,
                    20: 20,
                    10: 12.5,
                },
            },
        }

        # Dieci e Lotto (puntata base 1€)
        self._dieci_tiers = {
            10: 1_000_000,
            9: 10_000,
            8: 200,
            7: 20,
            6: 2,
        }

    # --- Helpers to handle NPC wallets (player still uses self.game.bank) ---
    def _spend_for_person(self, owner: str, amount: float, reason: str) -> bool:
        """Try to spend amount for a named person. Player uses global bank."""
        if owner == getattr(self.game, "fede", None) and hasattr(self.game, "fede"):
            # defensive: if owner passed as object, normalize
            owner = self.game.fede.name

        if owner == getattr(self.game, "fede", None) or owner == getattr(
            self.game.fede, "name", None
        ):
            return self.game.bank.spend(amount, reason)

        wallets = cast(dict[str, float], getattr(self.game, "person_wallets", {}))
        bal = float(wallets.get(owner, 0.0))
        if bal >= amount:
            wallets[owner] = bal - amount
            return True
        return False

    def _earn_for_person(self, owner: str, amount: float, reason: str) -> None:
        """Credit amount to named person (player uses global bank)."""
        if owner == getattr(self.game, "fede", None) or owner == getattr(
            self.game.fede, "name", None
        ):
            self.game.bank.earn(amount, reason)
            return
        wallets = cast(dict[str, float], getattr(self.game, "person_wallets", {}))
        wallets[owner] = wallets.get(owner, 0.0) + float(amount)

    def _get_ticket_count(self, person_name: str) -> int:
        return int(self.game.lottery.tickets_by_person.get(person_name, 0))

    def _increment_ticket_count(self, person_name: str, count: int = 1) -> None:
        current = self._get_ticket_count(person_name)
        self.game.lottery.tickets_by_person[person_name] = current + count

    def _is_scratch_unlocked(self, person_name: str) -> bool:
        return self._get_ticket_count(person_name) >= 10

    def _is_dieci_unlocked(self, person_name: str) -> bool:
        return self._get_ticket_count(person_name) >= 20

    def check_draw_time(self) -> bool:
        """Check if it's time to perform a lottery draw."""
        if self.game.time.day not in LOTTERY_DRAW_DAYS:
            return False
        if self.game.lottery.last_draw_day == self.game.time.day:
            return False  # Already drawn today
        if hour_of(self.game.time.minutes) < LOTTERY_DRAW_HOUR:
            return False
        return True

    def buy_quick_ticket(self, owner: str, count: int = 1) -> None:
        """Compra biglietti Superenalotto rapidi (NPC)."""
        for _ in range(max(0, count)):
            if not self._spend_for_person(owner, LOTTERY_TICKET_COST, f"Superenalotto ({owner})"):
                # cannot afford - skip further tickets
                return
            numbers = sorted(random.sample(range(1, 91), 6))
            self.game.lottery.npc_tickets.append(
                cast("NPCTicket", {"owner": owner, "numbers": numbers})
            )
            self.game.lottery.total_spent += LOTTERY_TICKET_COST
            self._increment_ticket_count(owner, 1)

    def lottery_menu(self) -> None:
        """Menu principale lotteria: mostra quando prossima estrazione e opzione Gioca"""
        from main import Choice

        # Calcola prossima estrazione
        today = self.game.time.day
        current_hour = hour_of(self.game.time.minutes)

        # Trova il prossimo giorno di estrazione
        next_draw_day = None
        for day_offset in range(7):
            check_day = (today + day_offset) % 7
            if check_day in LOTTERY_DRAW_DAYS:
                if day_offset > 0 or current_hour < LOTTERY_DRAW_HOUR:
                    next_draw_day = check_day
                    break

        if next_draw_day is None:
            next_draw_day = LOTTERY_DRAW_DAYS[0]

        day_name = DAYS[next_draw_day]

        player_name = self.game.fede.name
        tickets_count = self._get_ticket_count(player_name)

        lines = [
            "SUPERENALOTTO 6/90",
            f"Prossima estrazione: {day_name} 20:00\n",
            f"Schedine giocate: {tickets_count}",
            "4 numeri: 650€",
            "5 numeri: 8000€",
            "6 numeri: WIN FINALE ✨",
            "",
            "Sblocchi:",
            f"Gratta e Vinci: {'OK' if self._is_scratch_unlocked(player_name) else '10 schedine'}",
            f"Dieci e Lotto: {'OK' if self._is_dieci_unlocked(player_name) else '20 schedine'}",
        ]

        choices = [
            Choice("Superenalotto", "LOTTERY_PLAY"),
            Choice(
                "Gratta e Vinci",
                "LOTTERY_SCRATCH_MENU",
                disabled=not self._is_scratch_unlocked(player_name),
                reason="Sblocca dopo 10 schedine Superenalotto",
            ),
            Choice(
                "Dieci e Lotto",
                "LOTTERY_DIECI_MENU",
                disabled=not self._is_dieci_unlocked(player_name),
                reason="Sblocca dopo 20 schedine Superenalotto",
            ),
            Choice("Statistiche", "LOTTERY_STATS"),
            Choice("Indietro", "CLOSE"),
        ]

        self.game.say("Lotteria", lines, choices)

    def lottery_rules(self) -> None:
        """Mostra le regole"""
        from main import Choice

        lines = [
            "LOTTERIA 6/90\n",
            "• Scegli 6 numeri da 1 a 90",
            "• Estrazioni: lunedì, mercoledì, venerdì 20:00",
            "• 4 numeri: 650€",
            "• 5 numeri: 8000€",
            "• 6 numeri: VINCI IL LIVELLO! ✨\n",
            "Costo: 3€\n",
            "💡 Digita i numeri dalla TASTIERA",
            "   (oppure scegli casuali)",
        ]

        choices = [
            Choice("Digita i numeri", "LOTTERY_START_SELECTION"),
            Choice("Numeri casuali", "LOTTERY_RANDOM_FULL"),
            Choice("Indietro", "LOTTERY_MENU"),
        ]

        self.game.say("Lotteria", lines, choices)

    def lottery_start_selection(self) -> None:
        """Inizia la selezione sequenziale dei 6 numeri"""
        self.game.lottery.numbers = []
        self.game.lottery_current_selection = 0
        self.game.lottery_input_mode = True
        self.game.lottery_input_buffer = ""
        self.lottery_select_next_number()

    def lottery_select_next_number(self) -> None:
        """Mostra il prompt per il numero corrente (1-6)"""
        from main import Choice

        idx = self.game.lottery_current_selection

        if idx >= 6:
            # Finito! Mostra i numeri scelti e chiedi conferma
            self.game.lottery_input_mode = False
            self.lottery_confirm_selection()
            return

        lines = [f"━━━ NUMERO {idx + 1}/6 ━━━\n"]

        if self.game.lottery.numbers:
            selected_str = ", ".join(f"{n:02d}" for n in sorted(self.game.lottery.numbers))
            lines.append(f"✓ Scelti: [{selected_str}]\n")

        if self.game.lottery_input_buffer:
            lines.append(f"⌨ Digiti: {self.game.lottery_input_buffer}_")
        else:
            lines.append("⌨ Digita un numero da 1 a 90")

        lines.append("")
        lines.append("[ENTER] conferma | [BACKSPACE] cancella")
        lines.append("[ESC] annulla tutto")

        choices = [
            Choice("Annulla", "LOTTERY_MENU"),
        ]

        self.game.say("Lotteria - Selezione", lines, choices)

    def lottery_confirm_selection(self) -> None:
        """Mostra i 6 numeri scelti e chiede conferma compra"""
        from main import Choice

        nums_str = "  ".join(f"[{n:02d}]" for n in sorted(self.game.lottery.numbers))

        lines = [
            "I TUOI NUMERI:\n",
            f"{nums_str}\n",
            "Costo: 3.00€",
        ]

        choices = [
            Choice("✓ Conferma e compra", "LOTTERY_BUY"),
            Choice("↻ Ricomincia", "LOTTERY_START_SELECTION"),
            Choice("✗ Annulla", "LOTTERY_MENU"),
        ]

        self.game.say("Lotteria - Conferma", lines, choices)

    def lottery_buy(self) -> tuple[bool, str]:
        """Compra il biglietto.

        Returns:
            (success: bool, message: str)
        """
        from main import Choice

        if len(self.game.lottery.numbers) != 6:
            msg = "Devi avere 6 numeri!"
            self.game.say_fede(msg)
            return False, msg

        if not self.game.bank.spend(LOTTERY_TICKET_COST, "Biglietto lotteria"):
            msg = "Non ho abbastanza soldi. Mi servono 3€"
            self.game.say_fede(msg)
            return False, msg

        self.game.lottery.has_ticket = True
        self.game.lottery.total_spent += LOTTERY_TICKET_COST
        self.game.lottery_input_mode = False
        self._increment_ticket_count(self.game.fede.name, 1)

        nums_str = ", ".join(str(n) for n in sorted(self.game.lottery.numbers))
        msgs = [
            f"Biglietto comprato: {nums_str}",
            f"Numeri: {nums_str}. Spero bene.",
            f"Fatto. {nums_str}. Adesso spero.",
        ]

        msg = random.choice(msgs)
        self.game.say_fede(msg, [Choice("Chiudi", "CLOSE")])
        return True, msg

    def lottery_generate_random(self) -> None:
        """Genera 6 numeri casuali per la lotteria"""
        self.game.lottery.numbers = sorted(random.sample(range(1, 91), 6))
        self.game.lottery_input_mode = False

        msgs = [
            "Il computer decide. Va bene così.",
            "Casuali. Come tutto, del resto.",
            "Affido al fato. Che novità.",
        ]

        self.game.say_fede(random.choice(msgs))
        self.lottery_confirm_selection()

    def open_phone_lottery_menu(self) -> None:
        """Menu lotteria nel telefono"""
        self.lottery_menu()

    def open_lottery_stats(self) -> None:
        """Mostra statistiche lotteria (vincite passate, numeri più frequenti)"""
        from main import Choice

        lines = ["STATISTICHE LOTTERIA\n"]

        if self.game.lottery.winning_history:
            lines.append("Vincite recenti:")
            for entry in self.game.lottery.winning_history[-5:]:
                if len(entry) == 4:
                    day, matches, winnings, _player_nums = entry
                else:
                    day, matches, winnings = entry
                    _player_nums = []
                day_name = DAYS[day]
                lines.append(f"  {day_name}: {matches} numeri = {winnings:.0f}€")
        else:
            lines.append("Nessuna vincita ancora")

        lines.append(f"\nTotale speso: {self.game.lottery.total_spent:.1f}€")
        lines.append(f"Totale vinto: {self.game.lottery.total_won:.1f}€")

        choices = [Choice("Indietro", "LOTTERY_MENU")]
        self.game.say("Statistiche", lines, choices)

    def scratch_menu(self) -> None:
        from main import Choice

        lines = ["GRATTA E VINCI\n", "Scegli un biglietto:"]
        choices = []
        for key, data in self._scratch_games.items():
            label = data["label"]
            cost = float(data["cost"])
            choices.append(Choice(f"{label} ({cost:.0f}€)", "LOTTERY_SCRATCH_BUY", key))

        choices.append(Choice("Indietro", "LOTTERY_MENU"))
        self.game.say("Gratta e Vinci", lines, choices)

    def _roll_scratch_prize(self, game_key: str) -> float:
        data = self._scratch_games[game_key]
        raw_tiers = data.get("tiers", {})
        tiers: dict[int, float] = {int(k): float(v) for k, v in raw_tiers.items()}
        total_p = 0.0
        weighted: list[tuple[int, float]] = []
        for prize, odds in tiers.items():
            p = 1.0 / float(odds)
            total_p += p
            weighted.append((prize, p))

        roll = random.random()
        if roll > total_p:
            return 0.0

        pick = random.random() * total_p
        acc = 0.0
        for prize, p in weighted:
            acc += p
            if pick <= acc:
                return float(prize)
        return 0.0

    def scratch_buy(self, game_key: str) -> None:
        data = self._scratch_games.get(game_key)
        if not data:
            return
        cost = float(data["cost"])
        if not self.game.bank.spend(cost, f"Gratta e Vinci: {data['label']}"):
            self.game.say_fede("Non ho abbastanza soldi per il biglietto.")
            return

        prize = self._roll_scratch_prize(game_key)
        self.game.lottery.total_spent += cost

        name = self.game.fede.name
        self.game.lottery.scratch_played_by_person[name] = (
            self.game.lottery.scratch_played_by_person.get(name, 0) + 1
        )

        if prize > 0:
            self.game.lottery.total_won += prize
            self.game.bank.earn(prize, f"Gratta e Vinci: {data['label']}")
            self.game.queue_popup(
                "Gratta e Vinci",
                [self.game.fede.voice(f"Ho vinto {prize:,.0f}€!")],
            )
        else:
            self.game.queue_popup(
                "Gratta e Vinci",
                [self.game.fede.voice("Niente. Ho perso.")],
            )

    def dieci_menu(self) -> None:
        from main import Choice

        lines = [
            "DIECI E LOTTO\n",
            "Giocata con 10 numeri, estrazione di 20 numeri.",
            "Scegli 10 numeri (1-90) da tastiera.",
            "Scegli la puntata:",
        ]

        choices = [
            Choice("1€", "LOTTERY_DIECI_START_SELECTION", 1),
            Choice("2€", "LOTTERY_DIECI_START_SELECTION", 2),
            Choice("5€", "LOTTERY_DIECI_START_SELECTION", 5),
            Choice("10€", "LOTTERY_DIECI_START_SELECTION", 10),
            Choice("Numeri casuali", "LOTTERY_DIECI_RANDOM"),
            Choice("Indietro", "LOTTERY_MENU"),
        ]

        self.game.say("Dieci e Lotto", lines, choices)

    def dieci_generate_random(self) -> None:
        """Genera 10 numeri casuali per Dieci e Lotto e mostra conferma."""
        import random

        self.game.dieci_numbers = sorted(random.sample(range(1, 91), 10))
        self.game.dieci_input_mode = False
        self.dieci_confirm_selection()

    def dieci_start_selection(self, stake: int) -> None:
        """Inizia la selezione dei 10 numeri per Dieci e Lotto."""
        stake = int(stake)
        if stake <= 0:
            return

        self.game.dieci_numbers = []
        self.game.dieci_current_selection = 0
        self.game.dieci_input_mode = True
        self.game.dieci_input_buffer = ""
        self.game.dieci_pending_stake = stake
        self.dieci_select_next_number()

    def dieci_select_next_number(self) -> None:
        """Mostra il prompt per il numero corrente (1-10)."""
        from main import Choice

        idx = self.game.dieci_current_selection
        if idx >= 10:
            self.game.dieci_input_mode = False
            self.dieci_confirm_selection()
            return

        lines = [f"━━━ NUMERO {idx + 1}/10 ━━━\n"]

        if self.game.dieci_numbers:
            selected_str = ", ".join(f"{n:02d}" for n in sorted(self.game.dieci_numbers))
            lines.append(f"✓ Scelti: [{selected_str}]\n")

        if self.game.dieci_input_buffer:
            lines.append(f"⌨ Digiti: {self.game.dieci_input_buffer}_")
        else:
            lines.append("⌨ Digita un numero da 1 a 90")

        lines.append("")
        lines.append("[ENTER] conferma | [BACKSPACE] cancella")
        lines.append("[ESC] annulla tutto")

        choices = [
            Choice("Annulla", "LOTTERY_DIECI_MENU"),
        ]

        self.game.say("Dieci e Lotto - Selezione", lines, choices)

    def dieci_confirm_selection(self) -> None:
        """Mostra i 10 numeri scelti e chiede conferma."""
        from main import Choice

        nums_str = "  ".join(f"[{n:02d}]" for n in sorted(self.game.dieci_numbers))
        stake = int(self.game.dieci_pending_stake)

        lines = [
            "I TUOI NUMERI:\n",
            f"{nums_str}\n",
            f"Puntata: {stake:.0f}€",
        ]

        choices = [
            Choice("✓ Conferma e gioca", "LOTTERY_DIECI_PLAY"),
            Choice("↻ Ricomincia", "LOTTERY_DIECI_START_SELECTION", stake),
            Choice("✗ Annulla", "LOTTERY_DIECI_MENU"),
        ]

        self.game.say("Dieci e Lotto - Conferma", lines, choices)

    def dieci_play(self, stake: int | None) -> None:
        stake = int(stake) if stake is not None else int(self.game.dieci_pending_stake)
        if stake <= 0:
            return

        if len(self.game.dieci_numbers) != 10:
            self.game.say_fede("Devi scegliere 10 numeri.")
            return

        if not self.game.bank.spend(float(stake), "Dieci e Lotto"):
            self.game.say_fede("Non ho abbastanza soldi per giocare.")
            return

        self.game.lottery.total_spent += float(stake)
        name = self.game.fede.name
        self.game.lottery.dieci_played_by_person[name] = (
            self.game.lottery.dieci_played_by_person.get(name, 0) + 1
        )

        chosen = sorted(self.game.dieci_numbers)
        extracted = sorted(random.sample(range(1, 91), 20))
        matches = len(set(chosen) & set(extracted))
        base_prize = float(self._dieci_tiers.get(matches, 0))
        prize = base_prize * stake

        lines = [
            "Numeri giocati:",
            " ".join(f"[{n:02d}]" for n in chosen),
            "\nNumeri estratti:",
            " ".join(f"[{n:02d}]" for n in extracted),
        ]

        if prize > 0:
            self.game.lottery.total_won += prize
            self.game.bank.earn(prize, "Dieci e Lotto")
            lines.append(f"\nHai indovinato {matches} → {prize:,.0f}€")
        else:
            lines.append("\nNessuna vincita.")
        self.game.dieci_numbers = []
        self.game.dieci_input_buffer = ""
        self.game.dieci_input_mode = False

        self.game.queue_popup("Dieci e Lotto", lines)

    def _get_last_draw_anchor(self) -> tuple[int, float, float]:
        """Calcola l'ultima estrazione rispetto al tempo corrente.

        Returns:
            tuple[int, float, float]: (last_draw_day, last_draw_minutes, minutes_since_draw)
        """
        current_day = self.game.time.day
        current_minutes = self.game.time.minutes
        current_total = (current_day * 1440) + current_minutes

        draw_minute = LOTTERY_DRAW_HOUR * 60
        best_total: float | None = None

        for day in LOTTERY_DRAW_DAYS:
            draw_total = (day * 1440) + draw_minute
            if draw_total <= current_total:
                candidate = draw_total
            else:
                candidate = draw_total - (7 * 1440)

            if best_total is None or candidate > best_total:
                best_total = candidate

        if best_total is None:
            return current_day, float(current_minutes), 0.0

        minutes_since_draw = current_total - best_total
        last_draw_day = int((best_total // 1440) % 7)
        last_draw_minutes = float(best_total % 1440)
        return last_draw_day, last_draw_minutes, minutes_since_draw

    def _ensure_recent_draw_for_tv(self) -> None:
        """Backfill estrazione se è avvenuta durante sonno o salti temporali."""
        last_draw_day, last_draw_minutes, minutes_since_draw = self._get_last_draw_anchor()

        if minutes_since_draw > 1440:
            return

        if (
            not self.game.lottery.winning_numbers
            or self.game.lottery.last_draw_day != last_draw_day
        ):
            self.game.lottery.last_draw_day = last_draw_day
            self.game.lottery.last_draw_game_minutes = last_draw_minutes
            self.game.lottery.winning_numbers = sorted(random.sample(range(1, 91), 6))

            for num in self.game.lottery.winning_numbers:
                self.game.lottery.number_frequency[num] = (
                    self.game.lottery.number_frequency.get(num, 0) + 1
                )

        already_checked = any(
            entry[0] == last_draw_day for entry in self.game.lottery.winning_history
        )
        if self.game.lottery.has_ticket and not already_checked:
            original_day = self.game.time.day
            self.game.time.day = last_draw_day
            matches = len(set(self.game.lottery.numbers) & set(self.game.lottery.winning_numbers))
            if matches >= 4:
                self._handle_win(matches)
            else:
                self._handle_loss()
            self.game.time.day = original_day

    def show_tv_lotto_channel(self) -> None:
        """Mostra i risultati dell'ultima estrazione sul Canale Lotto"""
        from main import Choice

        self._ensure_recent_draw_for_tv()

        if not self.game.lottery.winning_numbers:
            self.game.say(
                "Canale Lotto",
                [
                    self.game.fede.voice("Il canale è acceso ma non ci sono estrazioni recenti."),
                    "Le estrazioni avvengono lunedì, mercoledì, venerdì alle 20:00",
                ],
                [Choice("Chiudi", "CLOSE")],
            )
            return

        # Controlla finestra di visibilità (24h dall'estrazione alle 20:00)
        # Calcola il numero di giorni trascorsi e i minuti nei 24h successivi
        days_since_draw = (self.game.time.day - self.game.lottery.last_draw_day) % 7
        minutes_into_current_day = self.game.time.minutes

        # Minuti totali dal momento dell'estrazione
        if days_since_draw == 0:
            # Stesso giorno: semplice differenza
            minutes_since_draw = minutes_into_current_day - self.game.lottery.last_draw_game_minutes
            # Se non è ancora passata l'ora dell'estrazione (20:00 = 1200 min), non mostra
            if minutes_since_draw < 0:
                self.game.say(
                    "Canale Lotto",
                    [
                        self.game.fede.voice("L'estrazione non è ancora avvenuta."),
                        "Torna dopo le 20:00",
                    ],
                    [Choice("Chiudi", "CLOSE")],
                )
                return
        else:
            # Giorni diversi: minuti rimanenti del giorno dell'estrazione + minuti dei giorni successivi
            minutes_since_draw = (
                (1440 - self.game.lottery.last_draw_game_minutes)
                + ((days_since_draw - 1) * 1440)
                + minutes_into_current_day
            )

        # Nega l'accesso se sono passate più di 24 ore dall'estrazione
        if minutes_since_draw > 1440:
            self.game.say(
                "Canale Lotto",
                [
                    self.game.fede.voice("L'estrazione è passata. Non la trasmettono più."),
                    "Controlla dopo le 20:00 nei giorni di estrazione",
                ],
                [Choice("Chiudi", "CLOSE")],
            )
            return

        # Mostra i risultati
        nums_str = "  ".join(f"[{n:02d}]" for n in self.game.lottery.winning_numbers)
        day_name = DAYS[self.game.lottery.last_draw_day]

        lines = [
            "═══ CANALE LOTTO ═══\n",
            f"Ultima estrazione: {day_name}\n",
            "NUMERI ESTRATTI:",
            f"{nums_str}\n",
        ]

        # Determina se ha giocato
        played_this_draw = False
        matches = 0
        winnings = 0.0
        your_numbers: list[int] = []

        if self.game.lottery.winning_history:
            for entry in reversed(self.game.lottery.winning_history):
                if len(entry) == 4:
                    day, match_count, win_amount, player_nums = entry
                else:
                    day, match_count, win_amount = entry
                    player_nums = []
                if day == self.game.lottery.last_draw_day:
                    played_this_draw = True
                    matches = match_count
                    winnings = win_amount
                    your_numbers = player_nums
                    break

        # Mostra numeri scelti dal PG
        if your_numbers:
            your_nums_str = "  ".join(f"[{n:02d}]" for n in your_numbers)
            lines.append("\nI TUOI NUMERI:")
            lines.append(f"{your_nums_str}\n")

        if played_this_draw:
            if matches >= 4:
                lines.append(f"🎉 HAI VINTO! {matches} numeri indovinati")
                lines.append(f"Premio: {winnings:.0f}€")
                lines.append("(Già accreditati sul tuo conto)")
            else:
                lines.append("✗ Nessun numero indovinato")
                lines.append("Riprova la prossima volta")
        else:
            lines.append("(Non hai giocato questa estrazione)")

        self.game.say("Canale Lotto", lines, [Choice("Chiudi", "CLOSE")])

    def update_lottery(self) -> None:
        """Controlla se è tempo di fare l'estrazione della lotteria"""
        if self.game.time.day not in LOTTERY_DRAW_DAYS:
            return

        if hour_of(self.game.time.minutes) < LOTTERY_DRAW_HOUR:
            return

        if self.game.lottery.last_draw_day != self.game.time.day:
            # Estrazione!
            self.game.lottery.last_draw_day = self.game.time.day
            self.game.lottery.last_draw_game_minutes = self.game.time.minutes
            self.game.lottery.winning_numbers = sorted(random.sample(range(1, 91), 6))

            # Aggiorna frequenza numeri
            for num in self.game.lottery.winning_numbers:
                self.game.lottery.number_frequency[num] = (
                    self.game.lottery.number_frequency.get(num, 0) + 1
                )

        if not self.game.lottery.winning_numbers:
            return

        if self.game.lottery.last_processed_draw_day == self.game.time.day:
            return

        npc_best_matches: dict[str, int] = {}

        # Player ticket
        if self.game.lottery.has_ticket:
            matches = len(set(self.game.lottery.numbers) & set(self.game.lottery.winning_numbers))
            if matches >= 4:
                self._handle_win(matches)
            else:
                self._handle_loss()

        # NPC tickets
        tickets = cast(list["NPCTicket"], list(self.game.lottery.npc_tickets))
        for ticket in tickets:
            owner = str(ticket.get("owner", ""))
            numbers = ticket.get("numbers", [])
            matches = len(set(numbers) & set(self.game.lottery.winning_numbers))
            if owner:
                npc_best_matches[owner] = max(npc_best_matches.get(owner, 0), matches)
            if matches >= 4:
                winnings = LOTTERY_WINNINGS.get(matches, 0.0)
                if winnings > 0:
                    self.game.lottery.total_won += winnings
                    # If the owner is the player, credit global bank, otherwise their personal wallet
                    self._earn_for_person(owner, winnings, "Superenalotto (NPC)")
                    # Reduce NPC frustrazione on win if NPC state exists
                    try:
                        if hasattr(self.game, "npc_system"):
                            npc_state = next(
                                (
                                    n
                                    for n in self.game.npc_system.npc_states
                                    if n.character.name == owner
                                ),
                                None,
                            )
                            if npc_state and hasattr(npc_state, "needs"):
                                fru_reduction = min(0.15, winnings / 10000.0)
                                try:
                                    npc_state.needs.add_frustrazione(-fru_reduction)
                                except Exception as e:
                                    # fallback: adjust numeric field
                                    logger.debug(
                                        "npc_state.needs.add_frustrazione failed for %s: %s",
                                        owner,
                                        e,
                                        exc_info=True,
                                    )
                                    npc_state.needs.frustrazione = max(
                                        0.0,
                                        getattr(npc_state.needs, "frustrazione", 0.0)
                                        - fru_reduction,
                                    )
                    except Exception as e:
                        logger.exception(
                            "Failed handling NPC lottery winnings for %s: %s",
                            owner,
                            e,
                            exc_info=True,
                        )

        if self._is_ludopatici_level() and npc_best_matches:
            for owner, matches in npc_best_matches.items():
                self._queue_ludopatico_reaction(owner, matches)

        # Reset NPC tickets after draw
        self.game.lottery.npc_tickets = []
        self.game.lottery.last_processed_draw_day = self.game.time.day

    def _is_ludopatici_level(self) -> bool:
        current = getattr(self.game, "current_level", None)
        return bool(current and current.level_num == 4)

    def _npc_voice(self, name: str, raw: str) -> str:
        if hasattr(self.game, "npc_system"):
            for npc_state in self.game.npc_system.npc_states:
                if npc_state.character.name == name:
                    voice_callable = getattr(npc_state.character, "voice", None)
                    if callable(voice_callable):
                        return str(voice_callable(raw))
                    else:
                        # Fallback if voice not callable
                        return raw if raw.endswith(".") else raw + "."
        result: str = raw if raw.endswith(".") else raw + "."
        return result

    def _queue_ludopatico_reaction(self, owner: str, matches: int) -> None:
        if not owner:
            return

        if matches >= 6:
            options = [
                "Sei numeri. Sto tremando.",
                "È il sei. Non ci credo.",
                "Ho fatto il sei. Non può essere vero.",
            ]
        elif matches == 5:
            options = [
                "Cinque numeri. Non mi fermo più.",
                "Cinque! Oggi sono benedetto.",
                "Cinque numeri. È un segno.",
            ]
        elif matches == 4:
            options = [
                "Quattro numeri. Si va avanti.",
                "Quattro. Almeno qualcosa.",
                "Non è il jackpot, ma è una vincita.",
            ]
        else:
            options = [
                "Niente. Sempre niente.",
                "Ho buttato soldi. Di nuovo.",
                "Perso. Domani ci riprovo.",
            ]

        line = self._npc_voice(owner, random.choice(options))
        self.game.queue_popup(owner, [line])

    def _handle_win(self, matches: int) -> None:
        """Gestisce una vincita alla lotteria"""
        winnings = LOTTERY_WINNINGS.get(matches, 0.0)
        self.game.lottery.last_winnings = winnings
        self.game.lottery.total_won += winnings
        self.game.bank.earn(winnings, f"Lotteria ({matches} numeri indovinati)")

        # Statistiche serie
        self.game.lottery.consecutive_wins += 1
        self.game.lottery.consecutive_losses = 0

        # Storico (con i numeri giocati)
        self.game.lottery.winning_history.append(
            (self.game.time.day, matches, winnings, sorted(self.game.lottery.numbers))
        )
        if len(self.game.lottery.winning_history) > 20:
            self.game.lottery.winning_history.pop(0)

        # Dialoghi di vincita
        if self.game.lottery.consecutive_wins >= 3:
            reaction = random.choice(
                [
                    "Ok. Adesso è strano.",
                    "Non è normale. Questo non è normale.",
                    "Ancora? Come?",
                    "Aspetta… è la terza volta.",
                ]
            )
        elif matches == 6:
            reaction = random.choice(
                [
                    "Mi sono quasi sentita male.",
                    "Ho vinto il milione. Ha detto proprio così.",
                    "Il milione. Il primo milione di una persona che vive così.",
                    "Non è vero. Non è vero? È vero.",
                ]
            )
        elif matches == 5:
            reaction = random.choice(
                [
                    "Mille euro. È un'esagerazione.",
                    "Cinque numeri. Non mi aspettavo niente e invece.",
                    "Mille euro. Potrei… potrei fare qualcosa.",
                ]
            )
        else:  # 4
            reaction = random.choice(
                [
                    "Duecentocinquanta euro. Va bene.",
                    "Ho indovinato 4. Non è una disfatta.",
                    "Qualcosa. Almeno non ho perso tutto.",
                ]
            )

        # Riduzione frustrazione
        fru_reduction = min(0.15, winnings / 10000.0)
        self.game.fede.add_frustrazione(-fru_reduction)

        lines = [
            self.game.fede.voice(reaction),
            f"Estrazione: {', '.join(str(n) for n in self.game.lottery.winning_numbers)}",
            f"I tuoi: {', '.join(str(n) for n in sorted(self.game.lottery.numbers))}",
            f"Indovinati: {matches} → {winnings:.2f}€",
        ]

        self.game.queue_popup("Lotteria!", lines)
        self.game.lottery.has_ticket = False
        self.game.lottery.numbers = []

    def _handle_loss(self) -> None:
        """Gestisce una perdita alla lotteria"""
        self.game.lottery.consecutive_wins = 0
        self.game.lottery.consecutive_losses += 1

        # Storico (con i numeri giocati)
        self.game.lottery.winning_history.append(
            (self.game.time.day, 0, 0.0, sorted(self.game.lottery.numbers))
        )
        if len(self.game.lottery.winning_history) > 20:
            self.game.lottery.winning_history.pop(0)

        # Reazioni diverse in base alle perdite di fila
        if self.game.lottery.consecutive_losses >= 5:
            loss_messages = [
                "Non ce la faccio. Proprio no.",
                "Cinque volte. Cinque volte di fila.",
                "È una cosa personale, ormai.",
            ]
        elif self.game.lottery.consecutive_losses >= 3:
            loss_messages = [
                "Ancora niente. Sai com'è.",
                "Non stavolta. Mai stavolta.",
                "Il solito risultato.",
            ]
        else:
            loss_messages = [
                "Non è andata.",
                "Non stavolta.",
                "Niente. Come al solito.",
                "Vabbè. Mi aspettavo peggio, almeno.",
                "Ho speso tre euro per niente. Logico.",
                "Nessuno indovinato. È la normalità qui.",
            ]

        # Aumento frustrazione
        self.game.fede.add_frustrazione(0.03)

        lines = [
            self.game.fede.voice(random.choice(loss_messages)),
            f"Estrazione: {', '.join(str(n) for n in self.game.lottery.winning_numbers)}",
            f"I tuoi: {', '.join(str(n) for n in sorted(self.game.lottery.numbers))}",
            "Nessuno.",
        ]

        self.game.queue_popup("Estrazione lotteria", lines)
        self.game.lottery.has_ticket = False
        self.game.lottery.numbers = []
