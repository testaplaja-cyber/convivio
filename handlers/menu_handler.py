"""
Menu Handler - Gestisce tutti i menu del gioco
Estratto da main.py durante refactoring Fase 1
"""

import logging
from typing import TYPE_CHECKING, cast

logger = logging.getLogger(__name__)

from config import DAYS
from data_food import ALTRO_MENU, DELIVERY_MENU, PRICE_MAP, RECIPES
from models import Choice
from models.utils import SAVE_SLOTS, fmt_time, get_save_slot_info, is_night

if TYPE_CHECKING:
    from game_protocol import GameProtocol as GameType
    from models.game_events import DeliveryState


class MenuHandler:
    """Gestisce l'apertura e la logica di tutti i menu del gioco."""

    def __init__(self, game: "GameType"):
        self.game = game

    # -----------------------------
    # Phone Menus
    # -----------------------------
    def open_phone(self) -> None:
        """Menu principale telefono"""
        dayname = DAYS[self.game.time.day]
        t = fmt_time(self.game.time.minutes)

        lines = [f"{dayname} {t}"]
        if (
            self.game.delivery.active
            and (not self.game.delivery.picked_up)
            and (not self.game.delivery.lost)
        ):
            if self.game.delivery.arrived:
                lines.append("Notifica: il rider è sotto.")
            else:
                remaining = max(
                    0.0,
                    (self.game.delivery.ordered_at_real + self.game.delivery.eta_real)
                    - self.game.real_elapsed,
                )
                lines.append(f"Ordine in corso: {self.game.delivery.food} (circa {remaining:.0f}s)")

        choices = [
            Choice("Ordina cibo", "PHONE_ORDER_MENU"),
            Choice("Banca", "PHONE_BANK"),
            Choice("Notizie", "PHONE_NEWS"),
            Choice("Vedi spese coinquilini", "PHONE_VIEW_OTHER_SPESA"),
            Choice("Lotteria", "PHONE_LOTTERY_MENU"),
            Choice("Inventario", "PHONE_INVENTORY"),
            Choice("Scroll", "PHONE_SCROLL"),
            Choice("Chiudi", "CLOSE"),
        ]
        self.game.say("Smartphone", lines, choices)

    def open_phone_order_menu(self) -> None:
        """Menu ordini cibo"""
        choices = []
        night = is_night(self.game.time.minutes)

        for name, _, _ in DELIVERY_MENU:
            # Schimicata notturna: solo di notte, con prezzo dinamico
            if name == "Schimicata notturna":
                if not night:
                    continue
                hunger = self.game.fede.needs.hunger_level()
                price = 10.0 + (1.0 - hunger) * 18.0
                choices.append(Choice(f"{name} • {price:.0f}€", "PHONE_ORDER", (name, price)))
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
                continue
            elif name in ALTRO_MENU:
                continue
            else:
                price = PRICE_MAP[name]
                choices.append(Choice(f"{name} • {price:.0f}€", "PHONE_ORDER", name))

        choices.append(Choice("Spesa a domicilio", "PHONE_SPESA_MENU"))
        choices.append(Choice("Altro", "PHONE_ALTRO_MENU"))
        choices.append(Choice("Indietro", "PHONE_BACK"))
        self.game.say("Ordina d'asporto", ["Scegli cosa ordinare."], choices)

    def open_phone_altro_menu(self) -> None:
        """Menu per ordinare elementi speciali (Altro)"""
        choices = []
        for name in ALTRO_MENU:
            price = PRICE_MAP[name]
            choices.append(Choice(f"{name} • {price:.0f}€", "PHONE_ORDER", name))
        choices.append(Choice("Indietro", "PHONE_ORDER_MENU"))
        self.game.say("Altro", ["Scegli cosa ordinare."], choices)

    def open_phone_spesa_menu(self) -> None:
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

        lines = ["Carrello spesa:"]
        if self.game.spesa_cart:
            total_price = 0.0
            for item_name, qty in self.game.spesa_cart.items():
                price = PRICE_MAP[item_name]
                item_total = price * qty
                total_price += item_total
                lines.append(f"  {item_name} x{qty} • {item_total:.2f}€")
            lines.append(f"Totale: {total_price:.2f}€")
        else:
            lines.append("(vuoto)")

        lines.append("")
        lines.append("Aggiungi ingredienti:")

        for item_name in spesa_items:
            qty = self.game.spesa_cart.get(item_name, 0)
            price = PRICE_MAP[item_name]
            label = f"{item_name} [{qty}] • {price:.2f}€"
            choices.append(Choice(label, "SPESA_ADD", item_name))

        choices.append(Choice("", "CLOSE"))
        if self.game.spesa_cart:
            choices.append(Choice("Ordina carrello", "SPESA_CHECKOUT"))
        choices.append(Choice("Svuota carrello", "SPESA_CLEAR"))
        choices.append(Choice("Indietro", "PHONE_BACK"))

        self.game.say("Spesa a domicilio", lines, choices)
        if 0 <= self.game.spesa_last_sel < len(self.game.dialogue.choices):
            self.game.dialogue.sel = self.game.spesa_last_sel

    def open_phone_view_other_spesa(self) -> None:
        """Mostra le spese dei coinquilini e le consegne arrivate non ritirate."""
        lines = ["Spese coinquilini:\n"]
        choices = []

        # Pending arrived deliveries (non raccolte)
        pending = cast(list["DeliveryState"], getattr(self.game, "pending_deliveries", []))
        for d in pending:
            if getattr(d, "arrived", False) and (not getattr(d, "picked_up", False)) and d.owner:
                label = f"{d.owner}: {getattr(d, 'food', 'Spesa')} (arrivata)"
                choices.append(Choice(label, "VIEW_PENDING", d.owner))

        # Stored person_spesa (already picked up by owner)
        ps = cast(dict[str, list[tuple[str, int]]], getattr(self.game, "person_spesa", {}))
        for owner, items in ps.items():
            if not items:
                continue
            lines.append(f"{owner} ha {len(items)} item(s)")
            for idx, (iname, qty) in enumerate(items):
                label = f"  {iname} x{qty} — di {owner}"
                # payload: (owner, index)
                choices.append(Choice(label, "STEAL_FROM_PERSON_SPESA", (owner, idx)))

        if not choices:
            choices = [Choice("Nessuna spesa visibile", "CLOSE")]
        else:
            choices.append(Choice("Indietro", "PHONE_BACK"))

        self.game.say("Spese coinquilini", lines, choices)

    def open_phone_inventory(self) -> None:
        """Mostra inventario e permette di rimettere cose in frigo"""
        if not self.game.fede.inventory:
            self.game.say("Inventario", ["Niente in mano"], [Choice("Indietro", "PHONE_BACK")])
            return

        choices = []
        for idx, item in enumerate(self.game.fede.inventory):
            owner_label = ""
            try:
                if (
                    hasattr(item, "owner")
                    and item.owner
                    and item.owner != getattr(self.game.fede, "name", "")
                ):
                    owner_label = f" — di {item.owner}"
            except Exception as e:
                logger.debug("Failed reading item.owner for inventory: %s", e, exc_info=True)
                owner_label = ""
            choices.append(
                Choice(f"Rimetti in frigo: {item.name}{owner_label}", "INVENTORY_STORE_FRIDGE", idx)
            )

        choices.append(Choice("Chiudi", "PHONE_BACK"))
        self.game.say("Inventario", [f"Hai {len(self.game.fede.inventory)} cose in mano:"], choices)

    def open_phone_bank(self) -> None:
        """Mostra saldo e ultimi movimenti"""
        lines = ["Banca\n"]
        lines.append(f"Saldo: {self.game.bank.saldo:.2f}€")
        lines.append("")
        if not self.game.bank.history:
            lines.append("Nessun movimento recente.")
        else:
            lines.append("Ultimi movimenti:")
            for t, amt, reason in list(self.game.bank.history)[-10:][::-1]:
                sign = "" if amt < 0 else "+"
                lines.append(f"  {t}: {sign}{amt:.2f}€ — {reason}")

        choices = [Choice("Indietro", "PHONE_BACK")]
        self.game.say("Banca", lines, choices)

    def open_phone_news(self) -> None:
        """Delega al news_handler"""
        self.game.news_handler.open_phone_news()

    def open_phone_saves(self) -> None:
        """Menu per salvare/caricare gioco"""
        lines = ["Scegli uno slot. Salva per sovrascrivere."]
        choices = []

        for slot in range(SAVE_SLOTS):
            info = get_save_slot_info(slot)
            label = f"Slot {slot + 1}"
            if info:
                label += f" ({info})"
            else:
                label += " (Vuoto)"
            choices.append(Choice(label, "PHONE_SAVE_SLOT", slot))

        choices.append(Choice("---", "CLOSE", disabled=True))
        choices.append(Choice("Indietro", "PHONE_BACK"))

        self.game.say("Salva/Carica", lines, choices)

    # -----------------------------
    # Inventory / Borsa Menus
    # -----------------------------
    def open_inventory_menu(self) -> None:
        """Menu borsa: inventario + salva/carica"""
        lines = ["Borsa\n"]
        choices = []

        if self.game.fede.inventory:
            lines.append("Oggetti:")
            for idx, item in enumerate(self.game.fede.inventory):
                owner_label = ""
                try:
                    if (
                        hasattr(item, "owner")
                        and item.owner
                        and item.owner != getattr(self.game.fede, "name", "")
                    ):
                        owner_label = f" — di {item.owner}"
                except Exception as e:
                    logger.debug(
                        "Failed reading item.owner for inventory menu: %s", e, exc_info=True
                    )
                    owner_label = ""
                lines.append(f"  • {item.name}{owner_label}")
                choices.append(Choice(f"Ispeziona: {item.name}{owner_label}", "ITEM_INSPECT", idx))
            lines.append("")
        else:
            lines.append("Inventario vuoto.\n")

        choices.append(Choice("Salva/Carica", "BORSA_SAVES"))
        choices.append(Choice("Chiudi", "CLOSE"))
        self.game.say("Borsa", lines, choices)

    def open_borsa_saves(self) -> None:
        """Menu salvataggio dalla borsa"""
        lines = ["Scegli uno slot. Salva per sovrascrivere."]
        choices = []

        for slot in range(SAVE_SLOTS):
            info = get_save_slot_info(slot)
            label = f"Slot {slot + 1}"
            if info:
                label += f" ({info})"
            else:
                label += " (Vuoto)"
            choices.append(Choice(label, "PHONE_SAVE_SLOT", slot))

        choices.append(Choice("---", "CLOSE", disabled=True))
        choices.append(Choice("Indietro", "BORSA_BACK"))

        self.game.say("Salva/Carica", lines, choices)

    def inspect_item(self, idx: int) -> None:
        """Ispeziona un oggetto dell'inventario"""
        if idx < 0 or idx >= len(self.game.fede.inventory):
            return

        item = self.game.fede.inventory[idx]
        header_name = item.name
        try:
            owner = getattr(item, "owner", None)
            if owner and owner != getattr(self.game.fede, "name", ""):
                header_name = f"{header_name} — di {owner}"
        except Exception as e:
            logger.debug("Error checking item owner in inspect_item: %s", e, exc_info=True)
        lines = [f"{header_name}\n", item.description]

        choices = []
        if item.item_type == "wallet":
            lines.append("\n--- CARTA D'IDENTITÀ ---")
            lines.append(f"Nome: {self.game.fede.name}")
            lines.append(f"Mood: {self.game.fede.mood_tag()}")
            lines.append(f"Frustrazione: {self.game.fede.needs.frustrazione:.2f}")
            lines.append(f"Soldi: {self.game.bank.saldo:.2f}€")
        elif item.item_type == "keys":
            lines.append("\nLe chiavi di casa. Almeno qualcosa di mio.")

        choices.append(Choice("Indietro", "PHONE_INVENTORY"))
        self.game.say("Dettagli", lines, choices)

    # -----------------------------
    # Recipe / Cooking Menus
    # -----------------------------
    def show_recipes_menu(self) -> None:
        """Mostra il menu con le ricette scoperte"""
        lines = ["Cosa cucini?\n"]
        choices = []

        if not self.game.learned_recipes:
            lines.append(self.game.fede.voice("Non so cucinare niente ancora..."))
            choices.append(Choice("Indietro", "CLOSE"))
            self.game.say("Cucina", lines, choices)
            return

        for recipe_name in sorted(self.game.learned_recipes):
            can_cook = self.game._can_cook_recipe(recipe_name)
            ingredients, _, cook_time = RECIPES[recipe_name]

            status = "✓" if can_cook else "✗"
            label = f"{status} {recipe_name} ({cook_time} min)"

            choices.append(Choice(label, "SHOW_RECIPE_INGREDIENTS", recipe_name))

        choices.append(Choice("Indietro", "CLOSE"))
        self.game.say("Cucina", lines, choices)

    def show_recipe_ingredients(self, recipe_name: str) -> None:
        """Mostra gli ingredienti di una ricetta imparata"""
        if recipe_name not in RECIPES:
            self.game.say_fede("Ricetta non trovata")
            return

        ingredients, _, cook_time = RECIPES[recipe_name]
        can_cook = self.game._can_cook_recipe(recipe_name)

        lines = [f"{recipe_name} ({cook_time} min)\n"]
        lines.append("Ingredienti:\n")

        for ing_name, qty_needed in ingredients:
            count_have = self.game._count_ingredient_in_storage(ing_name)
            status = "✓" if count_have >= qty_needed else "✗"
            lines.append(f"  {status} {ing_name} ({qty_needed})")

        choices = []
        if can_cook:
            choices.append(Choice("Cucina!", "COOK_RECIPE", recipe_name))
        else:
            missing = self.game._get_missing_ingredients(recipe_name)
            missing_str = ", ".join(missing)
            choices.append(Choice("Mancano: " + missing_str, "CLOSE", disabled=True))

        choices.append(Choice("Indietro", "SHOW_RECIPES"))
        self.game.say("Ricetta", lines, choices)

    def select_recipe_ingredients(self, recipe_name: str) -> None:
        """Selezione ingredienti per ricetta"""
        if recipe_name not in RECIPES:
            self.game.say_fede("Ricetta non trovata")
            return

        ingredients, _, cook_time = RECIPES[recipe_name]

        if recipe_name in self.game.learned_recipes:
            self.game._cook_recipe(recipe_name)
        else:
            lines = [
                self.game.fede.voice(f"Come faccio {recipe_name}?"),
                self.game.fede.voice("Scelgo gli ingredienti..."),
                "",
            ]

            for ing_name, qty_needed in ingredients:
                lines.append(f"  {ing_name} x{qty_needed}")

            choices = []
            for idx, item in enumerate(self.game.fede.inventory):
                owner_label = ""
                try:
                    if (
                        hasattr(item, "owner")
                        and item.owner
                        and item.owner != getattr(self.game.fede, "name", "")
                    ):
                        owner_label = f" — di {item.owner}"
                except Exception as e:
                    owner_label = ""
                    logger.debug(
                        "Failed to inspect item owner for inventory label: %s", e, exc_info=True
                    )
                choices.append(Choice(f"{item.name}{owner_label}", "RECIPE_USE_ITEM", idx))
            choices.append(Choice("Non cucino", "CLOSE"))
            self.game.say(recipe_name, lines, choices)

    # -----------------------------
    # Lottery Stats Menu
    # -----------------------------
    def open_lottery_stats(self) -> None:
        """Menu statistiche della lotteria"""
        lines = ["Statistiche lotteria\n"]

        if not self.game.lottery.winning_history:
            lines.append("Ancora nessuna estrazione.")
            self.game.say("Statistiche", lines, [Choice("Indietro", "PHONE_LOTTERY_MENU")])
            return

        lines.append("Ultimi risultati:")
        for _i, entry in enumerate(self.game.lottery.winning_history[-5:], 1):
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

        if self.game.lottery.number_frequency:
            lines.append("\nNumeri più estratti:")
            sorted_nums = sorted(
                self.game.lottery.number_frequency.items(), key=lambda x: x[1], reverse=True
            )[:5]
            freq_str = ", ".join(f"{n}({c})" for n, c in sorted_nums)
            lines.append(f"  {freq_str}")

            lines.append("\nNumeri meno estratti:")
            all_nums = set(range(1, 91))
            extracted = set(self.game.lottery.number_frequency.keys())
            never = all_nums - extracted
            if never:
                never_sample = sorted(list(never))[:5]
                lines.append(f"  Mai: {', '.join(str(n) for n in never_sample)}")

        if self.game.lottery.consecutive_wins > 0:
            lines.append(f"\nVincite di fila: {self.game.lottery.consecutive_wins}")
        if self.game.lottery.consecutive_losses > 1:
            lines.append(f"Perdite di fila: {self.game.lottery.consecutive_losses}")

        self.game.say("Statistiche", lines, [Choice("Indietro", "PHONE_LOTTERY_MENU")])

    # -----------------------------
    # News / TV Menus
    # -----------------------------
    def show_news_menu(self) -> None:
        """Delega al news_handler"""
        self.game.news_handler.show_news_menu()

    def show_news_viewer(self, news_type: str = "general") -> None:
        """Delega al news_handler"""
        self.game.news_handler.show_news_viewer(news_type)

    def show_affari_tuoi_channel(self) -> None:
        """Show Affari Tuoi TV channel"""
        if not self.game.affari_tuoi_system.is_show_on_air():
            self.game.say_fede("Non è l'ora giusta per guardare Affari Tuoi!")
            return

        self.game.affari_tuoi_system.player_starts_watching(self.game.fede.region)
        contestant_region = self.game.affari_tuoi_system.state.contestant_region
        prize = self.game.affari_tuoi_system.state.contestant_prize
        player_won = self.game.affari_tuoi_system.state.contestant_won
        is_own_region = contestant_region == self.game.fede.region

        if player_won:
            if is_own_region:
                self.game.affari_tuoi_system.apply_victory_effect()
                self.game.say(
                    "Affari Tuoi",
                    [
                        self.game.fede.voice(
                            f"Sì! Il concorrente della {self.game.fede.region} ha vinto {prize}€! "
                            f"È la mia regione! Che bello! Sono felicissima!"
                        )
                    ],
                )
            else:
                self.game.say(
                    "Affari Tuoi",
                    [
                        self.game.fede.voice(
                            f"Congratulazioni al concorrente della {contestant_region}! "
                            f"Ha vinto {prize}€!"
                        )
                    ],
                )
        else:
            if is_own_region:
                self.game.affari_tuoi_system.apply_defeat_effect()
                self.game.say(
                    "Affari Tuoi",
                    [
                        self.game.fede.voice(
                            f"Oh no... il concorrente della {self.game.fede.region} ha perso... "
                            f"Poteva vincere {prize}€... È la mia regione! Che peccato!"
                        )
                    ],
                )
            else:
                self.game.say(
                    "Affari Tuoi",
                    [
                        self.game.fede.voice(
                            f"Il concorrente della {contestant_region} ha perso... Sfortuna..."
                        )
                    ],
                )
