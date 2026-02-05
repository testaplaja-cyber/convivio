"""Gestione menu lotteria"""

from collections.abc import Callable
import random
from typing import Any

from config import DAYS, LOTTERY_TICKET_COST
from core.resource_manager import ResourceManager
from models import Choice, LotteryState, TimeState

# Resource manager for UI assets (uses project `assets/` folder)
_rm = ResourceManager("assets")


def _load_ui_image(path: str, scale: float | None = None) -> Any:
    try:
        return _rm.load_image(path, scale)
    except Exception as e:
        import logging

        logger = logging.getLogger(__name__)
        logger.exception("ResourceManager.load_image failed for %s: %s", path, e, exc_info=True)
        return None


def open_phone_lottery_menu(lottery: LotteryState, say_func: Callable[..., None]) -> None:
    """Menu principale lotteria"""
    lines = ["Estrazione lotteria\n"]

    if lottery.has_ticket:
        nums_str = ", ".join(str(n) for n in sorted(lottery.numbers))
        lines.append(f"Biglietto attivo: {nums_str}")
    else:
        lines.append(f"Costo biglietto: {LOTTERY_TICKET_COST:.2f}€")
        if lottery.total_won > 0:
            lines.append(f"Guadagni totali: {lottery.total_won:.2f}€")
            net = lottery.total_won - lottery.total_spent
            if net > 0:
                lines.append(f"Netto: +{net:.2f}€")
            else:
                lines.append(f"Netto: {net:.2f}€")
        if lottery.total_spent > 0:
            lines.append(f"Speso: {lottery.total_spent:.2f}€")

    lines.append("")

    choices = []
    if lottery.has_ticket:
        lines.append("Hai già un biglietto per questa settimana.")
    else:
        choices.append(Choice("Compra biglietto", "LOTTERY_BUY"))

    choices.append(Choice("Statistiche", "LOTTERY_STATS"))
    choices.append(Choice("Indietro", "PHONE_BACK"))
    say_func("Lotteria", lines, choices)


def lottery_buy_menu(lottery: LotteryState, say_func: Callable[..., None]) -> None:
    """Menu per selezionare i 6 numeri con una UI migliore"""
    lines = ["Scegli 6 numeri da 1 a 90\n"]

    # Mostra i numeri scelti in modo prominente
    if lottery.numbers:
        nums_str = ", ".join(f"{n:2d}" for n in sorted(lottery.numbers))
        lines.append(f"✓ Scelti ({len(lottery.numbers)}/6): {nums_str}\n")
    else:
        lines.append(f"◯ Nessun numero scelto ({len(lottery.numbers)}/6)\n")

    choices = []

    # Pulsanti di azione
    if len(lottery.numbers) < 6:
        choices.append(Choice("┌─ Casuale", "LOTTERY_RANDOM"))
        choices.append(Choice("├─ Aggiungi numero", "LOTTERY_INPUT_NUM"))

    if len(lottery.numbers) > 0:
        choices.append(Choice("├─ Cancella ultimo", "LOTTERY_UNDO"))
        choices.append(Choice("└─ Pulisci tutto", "LOTTERY_CLEAR"))

    # Griglia compatta di numeri (2 righe da 15 numeri)
    if len(lottery.numbers) < 6:
        lines.append("\nNumeri disponibili (Pagina 1/6):")
        start = 1
        end = min(31, 91)

        num_count = 0
        for i in range(start, end):
            if i not in lottery.numbers and num_count < 15:
                choices.append(Choice(f"{i:2d}", "LOTTERY_SELECT_NUM", i))
                num_count += 1

    # Separatore
    choices.append(Choice("―――――", "CLOSE", disabled=True))

    # Conferma/Annulla
    if len(lottery.numbers) == 6:
        lines.append("\n✓ Completo! Conferma per pagare 3€")
        choices.append(Choice("CONFERMA", "LOTTERY_CONFIRM"))

    choices.append(Choice("Indietro", "PHONE_BACK"))
    say_func("Lotteria - Numeri", lines, choices)


def lottery_select_number(lottery: LotteryState, num: int, say_func: Callable[..., None]) -> None:
    """Seleziona un numero per la lotteria"""
    if num in lottery.numbers:
        lottery.numbers.remove(num)
    elif len(lottery.numbers) < 6:
        lottery.numbers.append(num)

    lottery_buy_menu(lottery, say_func)


def lottery_random(lottery: LotteryState, fede: Any, say_func: Callable[..., None]) -> None:
    """Genera 6 numeri casuali"""
    lottery.numbers = sorted(random.sample(range(1, 91), 6))
    msg = random.choice(
        [
            "Beh. Il computer decide.",
            "Casuale. Come tutto.",
            "Affidato al fato.",
            "Numeri. Tanto vale.",
        ]
    )
    say_func("Lotteria", [fede.voice(msg)], [Choice("Continua", "CLOSE")])
    lottery_buy_menu(lottery, say_func)


def lottery_clear(lottery: LotteryState, fede: Any, say_func: Callable[..., None]) -> None:
    """Cancella la selezione"""
    lottery.numbers = []
    say_func("Lotteria", [fede.voice("Reset. Ricomincio.")], [Choice("Continua", "CLOSE")])
    lottery_buy_menu(lottery, say_func)


def lottery_undo(lottery: LotteryState, fede: Any, say_func: Callable[..., None]) -> None:
    """Cancella l'ultimo numero"""
    if lottery.numbers:
        removed = lottery.numbers.pop()
        say_func(
            "Lotteria",
            [fede.voice(f"Ok, tolgo il {removed}.")],
            [Choice("Continua", "CLOSE")],
        )
        lottery_buy_menu(lottery, say_func)
    else:
        say_func("Lotteria", [fede.voice("Non c'è niente da togliere")])


def lottery_input_number(lottery: LotteryState, say_func: Callable[..., None]) -> None:
    """Apre un menu per selezionare un numero da aggiungere (1-90)"""
    lines = [
        "Inserisci un numero (1-90):\n",
        "Usa i pulsanti qui sotto oppure digita il numero\n",
    ]

    choices = []
    # Mostra numeri in griglia 2x15 (i primi 30)
    for i in range(1, 31):
        if i not in lottery.numbers:
            choices.append(Choice(f"{i:2d}", "LOTTERY_SELECT_NUM", i))

    choices.append(Choice("―――――", "CLOSE", disabled=True))
    choices.append(Choice("Pagina successiva", "LOTTERY_INPUT_NUM_2"))
    choices.append(Choice("Indietro", "PHONE_BACK"))

    say_func("Lotteria - Aggiungi numero", lines, choices)


def lottery_input_number_page2(lottery: LotteryState, say_func: Callable[..., None]) -> None:
    """Pagina 2 (31-60)"""
    lines = [
        "Inserisci un numero (31-60):\n",
    ]

    choices = []
    for i in range(31, 61):
        if i not in lottery.numbers:
            choices.append(Choice(f"{i:2d}", "LOTTERY_SELECT_NUM", i))

    choices.append(Choice("―――――", "CLOSE", disabled=True))
    choices.append(Choice("Pagina successiva", "LOTTERY_INPUT_NUM_3"))
    choices.append(Choice("Indietro", "LOTTERY_INPUT_NUM"))

    say_func("Lotteria - Aggiungi numero (2/3)", lines, choices)


def lottery_input_number_page3(lottery: LotteryState, say_func: Callable[..., None]) -> None:
    """Pagina 3 (61-90)"""
    lines = [
        "Inserisci un numero (61-90):\n",
    ]

    choices = []
    for i in range(61, 91):
        if i not in lottery.numbers:
            choices.append(Choice(f"{i:2d}", "LOTTERY_SELECT_NUM", i))

    choices.append(Choice("―――――", "CLOSE", disabled=True))
    choices.append(Choice("Indietro", "LOTTERY_INPUT_NUM_2"))

    say_func("Lotteria - Aggiungi numero (3/3)", lines, choices)


def lottery_confirm(
    lottery: LotteryState, fede: Any, bank: Any, say_func: Callable[..., None]
) -> None:
    """Conferma l'acquisto del biglietto"""
    if len(lottery.numbers) != 6:
        say_func("Lotteria", [fede.voice("Devi selezionare 6 numeri!")])
        return

    if not bank.spend(LOTTERY_TICKET_COST, "Biglietto lotteria"):
        say_func(
            "Lotteria",
            [fede.voice("Non ho abbastanza soldi. Mi servono 3€")],
        )
        return

    lottery.has_ticket = True
    lottery.total_spent += LOTTERY_TICKET_COST

    nums_str = ", ".join(str(n) for n in sorted(lottery.numbers))

    messages = [
        f"Biglietto comprato. Numeri: {nums_str}",
        f"Ok. Così. Ho questi sei numeri: {nums_str}",
        f"Via. {nums_str}. Adesso spero.",
        f"Fatto. {nums_str}. Il destino farà il resto.",
    ]

    say_func(
        "Lotteria",
        [fede.voice(random.choice(messages))],
        [Choice("Chiudi", "CLOSE")],
    )


def open_lottery_stats(
    lottery: LotteryState, time: TimeState, say_func: Callable[..., None]
) -> None:
    """Menu statistiche della lotteria"""
    lines = ["Statistiche lotteria\n"]

    if not lottery.winning_history:
        lines.append("Ancora nessuna estrazione.")
        say_func("Statistiche", lines, [Choice("Indietro", "PHONE_LOTTERY_MENU")])
        return

    # Ultimi risultati
    lines.append("Ultimi risultati:")
    for _i, entry in enumerate(lottery.winning_history[-5:], 1):
        if len(entry) == 4:
            day, matches, winnings, _player_nums = entry
        else:
            day, matches, winnings = entry
            _player_nums = []
        day_name = DAYS[day % 7]
        if matches == 0:
            lines.append(f"  {day_name}: niente")
        else:
            lines.append(f"  {day_name}: {matches} numeri → {winnings:.0f}€")

    # Numeri più/meno frequenti
    if lottery.number_frequency:
        lines.append("\nNumeri più estratti:")
        sorted_nums = sorted(lottery.number_frequency.items(), key=lambda x: x[1], reverse=True)[:5]
        freq_str = ", ".join(f"{n}({c})" for n, c in sorted_nums)
        lines.append(f"  {freq_str}")

        lines.append("\nNumeri meno estratti:")
        all_nums = set(range(1, 91))
        extracted = set(lottery.number_frequency.keys())
        never = all_nums - extracted
        if never:
            never_sample = sorted(list(never))[:5]
            lines.append(f"  Mai: {', '.join(str(n) for n in never_sample)}")

    # Serie
    if lottery.consecutive_wins > 0:
        lines.append(f"\nVincite di fila: {lottery.consecutive_wins}")
    if lottery.consecutive_losses > 1:
        lines.append(f"Perdite di fila: {lottery.consecutive_losses}")

    say_func("Statistiche", lines, [Choice("Indietro", "PHONE_LOTTERY_MENU")])
