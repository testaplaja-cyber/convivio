"""Handler per la gestione delle consegne nel gioco"""

import random
from typing import TYPE_CHECKING

from config import (
    DELIVERY_FEE_MAX,
    DELIVERY_FEE_MIN,
    DELIVERY_MEAN_REAL_SECONDS,
    DELIVERY_WAIT_REAL_SECONDS,
)
from data_food import DELIVERY_MENU, PRICE_MAP
from utils import is_night, weighted_choice

if TYPE_CHECKING:
    from game_protocol import GameProtocol


class DeliveryHandler:
    """Gestisce tutte le operazioni relative alle consegne"""

    def __init__(self, game: "GameProtocol") -> None:
        self.game = game

    def start_delivery(self, selection: str | tuple[str, float]) -> None:
        """Inizia una consegna di cibo"""
        from main import Choice
        from models.utils import pick_offerta_del_giorno, sample_delivery_eta

        if (
            self.game.delivery.active
            and not self.game.delivery.picked_up
            and not self.game.delivery.lost
        ):
            self.game.say_fede("Hai già un ordine in corso")
            return

        # Gestisci schimicata notturna con prezzo dinamico (tupla)
        nutrition_default = 0.75
        hot_default = False

        if isinstance(selection, tuple):
            # Schimicata notturna con prezzo dinamico
            food, dynamic_price = selection
            base_price = dynamic_price
        elif selection == "Offerta del giorno":
            food, nutrition_default, hot_default = pick_offerta_del_giorno()
            base_price = float(PRICE_MAP.get(food, 10.0))
        else:
            found = next((x for x in DELIVERY_MENU if x[0] == selection), None)
            if not found:
                self.game.say_fede("Non trovo quell'opzione")
                return
            food, nutrition_default, raw_hot = found
            base_price = float(PRICE_MAP.get(food, 10.0))
            hot_default = bool(raw_hot)

        # Calcola costo totale (prezzo + commissione consegna)
        delivery_fee = round(random.uniform(DELIVERY_FEE_MIN, DELIVERY_FEE_MAX), 2)

        # Sovrapprezzo di notte: +3€ per cibo delivery
        night = is_night(self.game.time.minutes)
        if night:
            delivery_fee += 3.0

        # Sovrapprezzo pioggia
        if self.game.weather.kind == "Pioggia":
            delivery_fee += 6.50 if night else 3.0

        total_cost = round(base_price + delivery_fee, 2)

        # Prova ad addebitare subito
        if not self.game.bank.spend(total_cost, f"Ordine {food} (consegna {delivery_fee:.2f}€)"):
            self.game.say_fede(
                f"Saldo insufficiente ({self.game.bank.saldo:.2f}€). Servono {total_cost:.2f}€ per {food}."
            )
            return

        # Store charged cost
        eta = sample_delivery_eta()
        self.game.delivery.cost = total_cost

        # Quality distribution
        q = weighted_choice([(0.18, 0), (0.62, 1), (0.20, 2)])
        if self.game.fede.arch.figlio_di_papa and random.random() < 0.18:
            q = min(2, int(q) + 1)

        self.game.delivery.reset()
        self.game.delivery.active = True
        self.game.delivery.food = food
        self.game.delivery.nutrition = float(nutrition_default)
        self.game.delivery.hot = bool(hot_default)
        self.game.delivery.quality = int(q)
        self.game.delivery.ordered_at_real = self.game.real_elapsed
        self.game.delivery.eta_real = eta

        self.game.say(
            "Smartphone",
            [self.game.fede.voice(f"Ordino {food.lower()}")],
            [Choice("Chiudi", "CLOSE")],
        )

    def start_spesa_delivery(self, owner: str | None = None) -> bool:
        """Ordina il carrello spesa (delegates to DeliverySystem)."""
        if hasattr(self.game, "delivery_system"):
            from typing import cast as type_cast

            return type_cast(bool, self.game.delivery_system.start_spesa_delivery(owner=owner))
        return False

        if not self.game.spesa_cart:
            self.game.say_fede("Carrello vuoto!")
            return

        if (
            self.game.delivery.active
            and not self.game.delivery.picked_up
            and not self.game.delivery.lost
        ):
            self.game.say_fede("Hai già un ordine in corso")
            return

        # Calcola totale carrello
        total_cost = 0.0
        items_list: list[str] = []
        spesa_items: list[tuple[str, int]] = []

        for item_name, qty in self.game.spesa_cart.items():
            price = PRICE_MAP.get(item_name, 0.0)
            item_cost = price * qty
            total_cost += item_cost
            items_list.append(f"{item_name} x{qty}")
            spesa_items.append((item_name, qty))

        # Aggiungi commissione consegna
        delivery_fee = round(random.uniform(DELIVERY_FEE_MIN, DELIVERY_FEE_MAX), 2)

        # Sovrapprezzo di notte: +5€ per spesa a domicilio
        night = is_night(self.game.time.minutes)
        if night:
            delivery_fee += 5.0

        # Sovrapprezzo pioggia
        if self.game.weather.kind == "Pioggia":
            delivery_fee += 6.50 if night else 3.0

        total_cost = round(total_cost + delivery_fee, 2)

        # Prova ad addebitare
        if not self.game.bank.spend(total_cost, f"Spesa ({delivery_fee:.2f}€ consegna)"):
            self.game.say_fede(
                f"Saldo insufficiente ({self.game.bank.saldo:.2f}€). Servono {total_cost:.2f}€."
            )
            return

        # Deprecated path; delegate to delivery_system
        return self.start_spesa_delivery(owner=None)

    def update_delivery(self, dt: float) -> None:
        """Aggiorna lo stato della consegna attiva"""
        if not self.game.delivery.active or self.game.delivery.picked_up or self.game.delivery.lost:
            return

        elapsed_since_order = self.game.real_elapsed - self.game.delivery.ordered_at_real

        # Frustrazione durante l'attesa (se in ritardo)
        if elapsed_since_order > DELIVERY_MEAN_REAL_SECONDS and not self.game.delivery.arrived:
            over = elapsed_since_order - DELIVERY_MEAN_REAL_SECONDS
            rate = 0.010 if self.game.delivery.hot else 0.006
            self.game.fede.add_frustrazione(rate * over * 0.05)

        # Controlla se è arrivato
        if not self.game.delivery.arrived:
            if elapsed_since_order >= self.game.delivery.eta_real:
                self.game.delivery.arrived = True
                self.game.delivery.arrived_at_real = self.game.real_elapsed
                self.game.queue_popup("Citofono", ["Driiin.", "È arrivato il rider."])
            return

        # Dopo l'arrivo: frustrazione per attesa alla porta
        waiting_after_arrival = self.game.real_elapsed - self.game.delivery.arrived_at_real
        rate_after = 0.014 if self.game.delivery.hot else 0.007
        self.game.fede.add_frustrazione(rate_after * dt)

        # Se attende troppo, consegna persa
        if waiting_after_arrival >= DELIVERY_WAIT_REAL_SECONDS:
            self._handle_delivery_timeout()

    def miss_delivery_due_to_sleep(self) -> None:
        """Gestisce consegna persa perché il PG dormiva"""
        if (
            self.game.delivery.active
            and self.game.delivery.arrived
            and not self.game.delivery.picked_up
            and not self.game.delivery.lost
        ):
            self.game.delivery.lost = True
            self.game.delivery.active = False
            self.game.fede.add_frustrazione(0.50 if self.game.delivery.hot else 0.28)
            self.game.queue_popup(
                "Federica",
                [self.game.fede.voice("Mi sono svegliata tardi. Il sacchetto no")],
            )

    def _handle_delivery_timeout(self) -> None:
        """Gestisce timeout della consegna alla porta"""
        self.game.delivery.lost = True
        self.game.delivery.active = False
        self.game.fede.add_frustrazione(0.45 if self.game.delivery.hot else 0.25)
        self.game.queue_popup("Federica", [self.game.fede.voice("Me lo sono perso. Perfetto")])

        # Penalità per consegna persa
        penalty = 5.0
        if self.game.bank.spend(penalty, "Penalità consegna persa"):
            self.game.queue_popup(
                "Banca",
                [
                    self.game.fede.voice(
                        f"Mi hanno addebitato {penalty:.2f}€ per la consegna persa. Che giornata."
                    )
                ],
            )
        else:
            self.game.queue_popup(
                "Banca",
                [
                    self.game.fede.voice(
                        "Non ho abbastanza soldi per la penale della consegna. Problema in sospeso."
                    )
                ],
            )

        if not self.game.rare.seen("rare_delivery_lost_first"):
            self.game.rare.mark("rare_delivery_lost_first")
            self.game.queue_popup(
                "Federica",
                [self.game.fede.voice("È incredibile quanto velocemente mi rovino da sola")],
            )
