"""Gestione menu phone e UI dialoghi"""

from collections.abc import Callable
import logging
import random
from typing import Any

from core.resource_manager import ResourceManager

# Resource manager for UI assets (uses project `assets/` folder)
_rm: ResourceManager = ResourceManager("assets")


def _load_ui_image(path: str, scale: float | None = None) -> Any | None:
    try:
        return _rm.load_image(path, scale)
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.exception("ResourceManager.load_image failed for %s: %s", path, e, exc_info=True)
        return None


from config import DAYS, MILAN_MOOD_DRAW, MILAN_MOOD_LOSS, MILAN_MOOD_WIN, SPORTS_NEWS_WEEKEND_PROB
from data_food import ALTRO_MENU, DELIVERY_MENU, PRICE_MAP
from models import (
    BankState,
    Choice,
    DeliveryState,
    Dialogue,
    Federica,
    NewsState,
    TimeState,
    fmt_time,
)
from utils import is_night

logger = logging.getLogger(__name__)

# ============================================================================
# PHONE MAIN
# ============================================================================


def open_phone(
    fede: Federica,
    delivery: DeliveryState,
    real_elapsed: float,
    time: TimeState,
    dialogue: Dialogue,
    say_func: Callable[[str, list[str], list[Choice]], None],
) -> None:
    """Apre il menu principale dello smartphone"""
    dayname = DAYS[time.day]
    t = fmt_time(time.minutes)

    lines = [f"{dayname} {t}"]
    if delivery.active and (not delivery.picked_up) and (not delivery.lost):
        if delivery.arrived:
            lines.append("Notifica: il rider è sotto.")
        else:
            remaining = max(0.0, (delivery.ordered_at_real + delivery.eta_real) - real_elapsed)
            lines.append(f"Ordine in corso: {delivery.food} (circa {remaining:.0f}s)")

    choices = [
        Choice("Ordina cibo", "PHONE_ORDER_MENU"),
        Choice("Banca", "PHONE_BANK"),
        Choice("Notizie", "PHONE_NEWS"),
        Choice("Lotteria", "PHONE_LOTTERY_MENU"),
        Choice("Inventario", "PHONE_INVENTORY"),
        Choice("Scroll", "PHONE_SCROLL"),
        Choice("Chiudi", "CLOSE"),
    ]
    say_func("Smartphone", lines, choices)


# ============================================================================
# ORDER MENU
# ============================================================================


def open_phone_order_menu(
    fede: Federica, time: TimeState, say_func: Callable[[str, list[str], list[Choice]], None]
) -> None:
    """Menu per ordinare cibo d'asporto"""
    choices = []
    night = is_night(time.minutes)

    for name, _, _ in DELIVERY_MENU:
        # Schimicata notturna: solo di notte, con prezzo dinamico
        if name == "Schimicata notturna":
            if not night:
                continue  # Skip se è giorno
            # Calcola prezzo dinamico basato sulla fame
            hunger = fede.needs.hunger_level()  # 0..1
            # hunger = 0 → molto fame → prezzo alto (28€)
            # hunger = 1 → no fame → prezzo basso (10€)
            price = 10.0 + (1.0 - hunger) * 18.0  # 10..28€
            choices.append(Choice(f"{name} • {price:.0f}€", "PHONE_ORDER", (name, price)))
        # Spesa: raggruppa in sottomenu
        elif name in [
            "Latte Fresco",
            "Pane",
            "Pasta di semola",
            "Uova (6)",
            "Riso",
            "Pollo",
            "Carne Bovina",
            "Passata Pomodoro",
            "Olio EVO",
            "Parmigiano",
            "Mele",
            "Patate",
            "Pomodori",
            "Caffè Macinato",
            "Acqua Minerale",
        ]:
            continue  # Skip per ora, le aggiungiamo al menu Spesa
        elif name in ALTRO_MENU:
            continue  # Skip per ora, le aggiungiamo al menu Altro
        else:
            # Prezzo fisso
            price = PRICE_MAP[name]
            choices.append(Choice(f"{name} • {price:.0f}€", "PHONE_ORDER", name))

    # Aggiungi opzione Spesa
    choices.append(Choice("Spesa a domicilio", "PHONE_SPESA_MENU"))
    choices.append(Choice("Altro", "PHONE_ALTRO_MENU"))
    choices.append(Choice("Indietro", "PHONE_BACK"))
    say_func("Ordina d'asporto", ["Scegli cosa ordinare."], choices)


def open_phone_altro_menu(say_func: Callable[[str, list[str], list[Choice]], None]) -> None:
    """Menu per ordinare elementi speciali (Altro)."""
    choices = []
    for name in ALTRO_MENU:
        price = PRICE_MAP[name]
        choices.append(Choice(f"{name} • {price:.0f}€", "PHONE_ORDER", name))
    choices.append(Choice("Indietro", "PHONE_ORDER_MENU"))
    say_func("Altro", ["Scegli cosa ordinare."], choices)


def open_phone_spesa_menu(
    spesa_cart: dict[str, int],
    spesa_last_sel: int,
    say_func: Callable[[str, list[str], list[Choice]], None],
    dialogue: Dialogue,
) -> None:
    """Menu per ordinare ingredienti a domicilio con carrello"""
    choices = []
    spesa_items = [
        "Latte Fresco",
        "Pane",
        "Pasta di semola",
        "Uova (6)",
        "Riso",
        "Pollo",
        "Carne Bovina",
        "Passata Pomodoro",
        "Olio EVO",
        "Parmigiano",
        "Mele",
        "Patate",
        "Pomodori",
        "Caffè Macinato",
        "Acqua Minerale",
    ]

    # Mostra carrello attuale
    lines = ["Carrello spesa:"]
    if spesa_cart:
        total_price = 0.0
        for item_name, qty in spesa_cart.items():
            price = PRICE_MAP[item_name]
            item_total = price * qty
            total_price += item_total
            lines.append(f"  {item_name} x{qty} • {item_total:.2f}€")
        lines.append(f"Totale: {total_price:.2f}€")
    else:
        lines.append("(vuoto)")

    lines.append("")
    lines.append("Aggiungi ingredienti:")

    # Ingredienti con quantità nel carrello
    for item_name in spesa_items:
        qty = spesa_cart.get(item_name, 0)
        price = PRICE_MAP[item_name]
        label = f"{item_name} [{qty}] • {price:.2f}€"
        choices.append(Choice(label, "SPESA_ADD", item_name))

    choices.append(Choice("", "CLOSE"))  # Separatore
    if spesa_cart:
        choices.append(Choice("Ordina carrello", "SPESA_CHECKOUT"))
    choices.append(Choice("Svuota carrello", "SPESA_CLEAR"))
    choices.append(Choice("Indietro", "PHONE_BACK"))

    say_func("Spesa a domicilio", lines, choices)
    # Ripristina la selezione precedente se è valida
    if 0 <= spesa_last_sel < len(dialogue.choices):
        dialogue.sel = spesa_last_sel


# ============================================================================
# BANK
# ============================================================================


def open_phone_bank(
    bank: BankState, say_func: Callable[[str, list[str], list[Choice]], None]
) -> None:
    """Mostra saldo e ultimi movimenti (fino a 10)"""
    lines = ["Banca\n"]
    lines.append(f"Saldo: {bank.saldo:.2f}€")
    lines.append("")
    if not bank.history:
        lines.append("Nessun movimento recente.")
    else:
        lines.append("Ultimi movimenti:")
        for t, amt, reason in list(bank.history)[-10:][::-1]:
            sign = "" if amt < 0 else "+"
            lines.append(f"  {t}: {sign}{amt:.2f}€ — {reason}")

    choices = [Choice("Indietro", "PHONE_BACK")]
    say_func("Banca", lines, choices)


# ============================================================================
# NEWS
# ============================================================================


def generate_news() -> tuple[str, float]:
    """Genera una notizia casuale (positiva/negativa) e ritorna (headline, sentiment)."""
    positive_headlines = [
        "Scoperta cura contro il cancro",
        "Record mondiale di sostenibilità",
        "Premio Nobel a ricercatore italiano",
        "Scoperta di una nuova energia rinnovabile",
        "Aumento dei salari nelle aziende tech",
    ]
    negative_headlines = [
        "Crisi economica in aumento",
        "Alluvioni nel nord Europa",
        "Inquinamento raggiunge livelli critici",
        "Aumento della disoccupazione",
        "Scandalo politico scoperto",
    ]

    if random.random() < 0.5:
        return (random.choice(positive_headlines), 0.08)
    else:
        return (random.choice(negative_headlines), -0.08)


def generate_sports_news() -> tuple[str, float]:
    """Genera notizia sportiva su Milan e ritorna (headline, sentiment adjustment)."""
    results = [
        ("Milan vince 2-1", 0.0),  # sentiment 0 = apply MILAN_MOOD_WIN
        ("Milan pareggia 1-1", 1.0),  # marker per draw
        ("Milan perde 0-2", -1.0),  # marker per loss
    ]
    result_text, marker = random.choice(results)
    return (result_text, marker)


def open_phone_news(
    fede: Federica,
    time: TimeState,
    news: NewsState,
    say_func: Callable[[str, list[str], list[Choice]], None],
) -> None:
    """Mostra le notizie e genera notizie sportive durante i weekend."""
    lines = ["Notizie\n"]

    # Check per notizie sportive weekend
    is_weekend = time.day in [5, 6]  # Sabato (5) e Domenica (6)
    if is_weekend and time.day != news.last_sports_check_day:
        if random.random() < SPORTS_NEWS_WEEKEND_PROB:
            headline, marker = generate_sports_news()

            if marker == 0.0:  # Win
                sentiment_change = -MILAN_MOOD_WIN  # Riduce frustrazione
                news.milan_last_result = "win"
                final_sentiment = sentiment_change
            elif marker == 1.0:  # Draw
                sentiment_change = random.choice([-MILAN_MOOD_DRAW, MILAN_MOOD_DRAW])
                news.milan_last_result = "draw"
                final_sentiment = sentiment_change
            else:  # Loss (-1.0)
                sentiment_change = MILAN_MOOD_LOSS  # Aumenta frustrazione
                news.milan_last_result = "loss"
                final_sentiment = sentiment_change

            # Applica effetto morale
            fede.add_frustrazione(final_sentiment)
            news.articles.append((headline, "sport", time.minutes))
            news.last_sports_check_day = time.day

    # Mostra ultime notizie
    if not news.articles:
        lines.append("Nessuna notizia disponibile.")
    else:
        for headline, category, _ in list(news.articles)[-5:][::-1]:
            label = "📰" if category == "general" else "⚽"
            lines.append(f"{label} {headline}")

    choices = [Choice("Indietro", "PHONE_BACK")]
    say_func("Notizie", lines, choices)


# ============================================================================
# INVENTORY
# ============================================================================


def open_phone_inventory(
    fede: Federica, say_func: Callable[[str, list[str], list[Choice]], None]
) -> None:
    """Mostra inventario e permette di rimettere cose in frigo"""
    if not fede.inventory:
        say_func("Inventario", ["Niente in mano"], [Choice("Indietro", "PHONE_BACK")])
        return

    choices = []
    for idx, item in enumerate(fede.inventory):
        owner_label = ""
        try:
            if hasattr(item, "owner") and item.owner and item.owner != getattr(fede, "name", ""):
                owner_label = f" — di {item.owner}"
        except Exception as e:
            logger.debug(
                "Failed to read item.owner for inventory item %s: %s",
                getattr(item, "name", None),
                e,
                exc_info=True,
            )
            owner_label = ""
        choices.append(
            Choice(f"Rimetti in frigo: {item.name}{owner_label}", "INVENTORY_STORE_FRIDGE", idx)
        )

    choices.append(Choice("Chiudi", "PHONE_BACK"))
    say_func(
        "Inventario",
        [f"Hai {len(fede.inventory)} cose in mano:"],
        choices,
    )


def inspect_item(
    fede: Federica,
    bank: BankState,
    idx: int,
    say_func: Callable[[str, list[str], list[Choice]], None],
) -> None:
    """Ispeziona un oggetto dell'inventario"""
    if idx < 0 or idx >= len(fede.inventory):
        return

    item = fede.inventory[idx]
    header_name = item.name
    try:
        owner = getattr(item, "owner", None)
        if owner and owner != getattr(fede, "name", ""):
            header_name = f"{header_name} — di {owner}"
    except Exception as e:
        logger.debug(
            "Error checking item owner for %s: %s", getattr(item, "name", None), e, exc_info=True
        )
    lines = [f"{header_name}\n", item.description]

    choices = []
    if item.item_type == "wallet":
        lines.append("\n--- CARTA D'IDENTITÀ ---")
        lines.append(f"Nome: {fede.name}")
        lines.append(f"Mood: {fede.mood_tag()}")
        lines.append(f"Frustrazione: {fede.needs.frustrazione:.2f}")
        lines.append(f"Soldi: {bank.saldo:.2f}€")
    elif item.item_type == "keys":
        lines.append("\nLe chiavi di casa. Almeno qualcosa di mio.")

    choices.append(Choice("Indietro", "PHONE_INVENTORY"))
    say_func("Dettagli", lines, choices)
