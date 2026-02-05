"""Sistema di gestione della lotteria"""

from collections.abc import Callable
import random

from config import LOTTERY_DRAW_DAYS, LOTTERY_DRAW_HOUR, LOTTERY_WINNINGS
from models import BankState, Federica, LotteryState, TimeState
from utils import hour_of


def update_lottery(
    lottery: LotteryState,
    time: TimeState,
    fede: Federica,
    bank: BankState,
    queue_popup_func: Callable[[str, list[str]], None],
) -> None:
    """Controlla se è tempo di fare l'estrazione della lotteria"""
    if not lottery.has_ticket:
        return

    # Controlla se è giorno di estrazione e se non l'abbiamo già fatto oggi
    if time.day not in LOTTERY_DRAW_DAYS:
        return

    if lottery.last_draw_day == time.day:
        return  # L'abbiamo già controllato oggi

    # Controlla se è passata l'ora dell'estrazione (20:00)
    if hour_of(time.minutes) < LOTTERY_DRAW_HOUR:
        return

    # Marchiamo che abbiamo fatto l'estrazione oggi
    lottery.last_draw_day = time.day
    lottery.last_draw_game_minutes = time.minutes  # Registra quando è avvenuta

    # Estrai 6 numeri casuali
    lottery.winning_numbers = sorted(random.sample(range(1, 91), 6))

    # Aggiorna frequenza numeri
    for num in lottery.winning_numbers:
        lottery.number_frequency[num] = lottery.number_frequency.get(num, 0) + 1

    # Conta i numeri indovinati
    matches: int = len(set(lottery.numbers) & set(lottery.winning_numbers))

    # Controlla se ha vinto
    if matches >= 4:
        winnings: float = LOTTERY_WINNINGS.get(matches, 0.0)
        lottery.last_winnings = winnings
        lottery.total_won += winnings
        bank.earn(winnings, f"Lotteria ({matches} numeri indovinati)")

        # Aggiorna statistiche serie
        lottery.consecutive_wins += 1
        lottery.consecutive_losses = 0

        # Aggiungi a storico (con i numeri giocati)
        lottery.winning_history.append((time.day, matches, winnings, sorted(lottery.numbers)))
        if len(lottery.winning_history) > 20:
            lottery.winning_history.pop(0)

        # Dialoghi di vincita basati su matches e serie
        if lottery.consecutive_wins >= 3:
            # Vincite di fila rari e scioccanti
            reaction: str = random.choice(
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

        # Effetto sulla frustrazione: vincita riduce frustrazione in base al premio
        fru_reduction: float = min(0.15, winnings / 10000.0)  # Vincite maggiori = più riduzione
        fede.add_frustrazione(-fru_reduction)

        # Mostra la vincita
        lines: list[str] = [
            fede.voice(reaction),
            f"Estrazione: {', '.join(str(n) for n in lottery.winning_numbers)}",
            f"I tuoi: {', '.join(str(n) for n in sorted(lottery.numbers))}",
            f"Indovinati: {matches} → {winnings:.2f}€",
        ]

        queue_popup_func("Lotteria!", lines)
        lottery.has_ticket = False
        lottery.numbers = []
    else:
        # Non ha vinto
        lottery.consecutive_wins = 0
        lottery.consecutive_losses += 1

        # Aggiungi a storico (con i numeri giocati)
        lottery.winning_history.append((time.day, 0, 0.0, sorted(lottery.numbers)))
        if len(lottery.winning_history) > 20:
            lottery.winning_history.pop(0)

        # Reazioni diverse in base alle perdite di fila
        if lottery.consecutive_losses >= 5:
            # Perdite multiple: disperato
            loss_messages: list[str] = [
                "Non ce la faccio. Proprio no.",
                "Cinque volte. Cinque volte di fila.",
                "È una cosa personale, ormai.",
            ]
        elif lottery.consecutive_losses >= 3:
            # Alcune perdite: rassegnato
            loss_messages = [
                "Ancora niente. Sai com'è.",
                "Non stavolta. Mai stavolta.",
                "Il solito risultato.",
            ]
        else:
            # Prima volta o sporadico: normale
            loss_messages = [
                "Non è andata.",
                "Non stavolta.",
                "Niente. Come al solito.",
                "Vabbè. Mi aspettavo peggio, almeno.",
                "Ho speso tre euro per niente. Logico.",
                "Nessuno indovinato. È la normalità qui.",
            ]

        # Effetto sulla frustrazione: perdita aumenta frustrazione
        fede.add_frustrazione(0.03)

        lines = [
            fede.voice(random.choice(loss_messages)),
            f"Estrazione: {', '.join(str(n) for n in lottery.winning_numbers)}",
            f"I tuoi: {', '.join(str(n) for n in sorted(lottery.numbers))}",
            "Nessuno.",
        ]

        queue_popup_func("Estrazione lotteria", lines)
        lottery.has_ticket = False
        lottery.numbers = []
