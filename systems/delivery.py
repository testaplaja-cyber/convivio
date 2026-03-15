"""Sistema di gestione delle consegne - FASE 9B Refactoring + Phase 7H Intent migration"""

import logging
import random

logger = logging.getLogger(__name__)
from typing import TYPE_CHECKING

from config import (
    DELIVERY_FEE_MAX,
    DELIVERY_FEE_MIN,
    DELIVERY_MEAN_REAL_SECONDS,
    DELIVERY_WAIT_REAL_SECONDS,
    GAME_MINUTES_PER_REAL_SECOND,
    SPESA_DELIVERY_REAL_SECONDS,
)
from data_food import DELIVERY_MENU, PRICE_MAP
from models.game_events import DeliveryState
from models.intents import Intent, IntentType
from utils import is_night, weighted_choice

if TYPE_CHECKING:
    from game_protocol import GameProtocol as GameType


class DeliverySystem:
    """Gestisce tutte le operazioni relative alle consegne (FASE 9B).

    Unifica la logica di DeliveryHandler e la funzione update_delivery.
    Responsabilità:
    - Iniziazione consegne (food e spesa)
    - Aggiornamento stato consegna
    - Gestione timeout e frustrazioni
    """

    def __init__(self, game: "GameType") -> None:
        """Inizializza il sistema di consegna con riferimento al gioco.

        Args:
            game: Istanza di Game per accesso allo stato globale.
        """
        self.game = game

    def start_delivery(self, selection: str | tuple[str, float], owner: str | None = None) -> bool:
        """Inizia una consegna di cibo.

        Args:
            selection: Nome del cibo, "Offerta del giorno", o tupla (cibo, prezzo).
        """
        from models.game_events import Choice, DeliveryState
        from models.utils import pick_offerta_del_giorno, sample_delivery_eta

        # If requesting for player (owner None or player's name), keep legacy single delivery
        is_player_order = owner is None or owner == getattr(self.game.fede, "name", None)

        if is_player_order:
            if (
                self.game.delivery.active
                and not self.game.delivery.picked_up
                and not self.game.delivery.lost
            ):
                self.game.say_fede("Hai già un ordine in corso")
                return False
        else:
            # Check pending deliveries for this owner
            pending = getattr(self.game, "pending_deliveries", [])
            if any(
                d.owner == owner and d.active and not d.picked_up and not d.lost for d in pending
            ):
                # Owner already has an active pending delivery
                return False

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
                return False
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

        # Prova ad addebitare subito: player's bank or owner's wallet
        if is_player_order:
            if not self.game.bank.spend(
                total_cost, f"Ordine {food} (consegna {delivery_fee:.2f}€)"
            ):
                self.game.say_fede(
                    f"Saldo insufficiente ({self.game.bank.saldo:.2f}€). Servono {total_cost:.2f}€ per {food}."
                )
                return False
        else:
            wallets = getattr(self.game, "person_wallets", {})
            balance = wallets.get(owner, 0.0)
            if balance < total_cost:
                # insufficient funds for this owner
                return False
            wallets[owner] = round(balance - total_cost, 2)

        # Store charged cost
        eta = sample_delivery_eta()
        self.game.delivery.cost = total_cost

        # Quality distribution
        q = weighted_choice([(0.18, 0), (0.62, 1), (0.20, 2)])
        if self.game.fede.arch.figlio_di_papa and random.random() < 0.18:
            q = min(2, int(q) + 1)

        if is_player_order:
            self.game.delivery.reset()
            self.game.delivery.active = True
            self.game.delivery.food = food
            self.game.delivery.nutrition = float(nutrition_default)
            self.game.delivery.hot = bool(hot_default)
            self.game.delivery.quality = int(q)
            self.game.delivery.ordered_at_real = self.game.real_elapsed
            self.game.delivery.eta_real = eta
            self.game.delivery.ordered_at_game_min = (
                self.game.time.day * 1440.0
            ) + self.game.time.minutes
            self.game.delivery.eta_game_min = eta * GAME_MINUTES_PER_REAL_SECOND

            self.game.say(
                "Smartphone",
                [self.game.fede.voice(f"Ordino {food.lower()}")],
                [Choice("Chiudi", "CLOSE")],
            )
            return True
        else:
            # Create owner-tagged delivery and append to pending_deliveries
            d = DeliveryState()
            d.owner = owner
            d.active = True
            d.food = food
            d.nutrition = float(nutrition_default)
            d.hot = bool(hot_default)
            d.quality = int(q)
            d.ordered_at_real = self.game.real_elapsed
            d.eta_real = eta
            d.ordered_at_game_min = (self.game.time.day * 1440.0) + self.game.time.minutes
            d.eta_game_min = eta * GAME_MINUTES_PER_REAL_SECOND
            d.cost = total_cost
            # Append to game's pending deliveries list
            if not hasattr(self.game, "pending_deliveries"):
                self.game.pending_deliveries = []
            self.game.pending_deliveries.append(d)
            return True

    def start_spesa_delivery(
        self, owner: str | None = None, spesa_items: list[tuple[str, int]] | None = None
    ) -> bool:
        """Ordina il carrello spesa.

        Args:
            owner: If provided, create an owner-tagged delivery (NPC); otherwise player.
        Returns:
            True if order started, False otherwise.
        """

        # If no spesa_items provided, require player's spesa_cart to be non-empty
        if spesa_items is None and (not getattr(self.game, "spesa_cart", {})):
            self.game.say_fede("Carrello vuoto!")
            return False

        # Player single-delivery check; NPCs use pending_deliveries
        is_player_order = owner is None or owner == getattr(self.game.fede, "name", None)
        if is_player_order:
            if (
                self.game.delivery.active
                and not self.game.delivery.picked_up
                and not self.game.delivery.lost
            ):
                self.game.say_fede("Hai già un ordine in corso")
                return False
        else:
            pending = getattr(self.game, "pending_deliveries", [])
            if any(
                d.owner == owner and d.active and not d.picked_up and not d.lost for d in pending
            ):
                return False

        # Calcola totale carrello
        total_cost = 0.0
        items_list: list[str] = []

        # If spesa_items provided (for NPC), use them; otherwise use player's cart
        if spesa_items is None:
            spesa_items = []
            for item_name, qty in self.game.spesa_cart.items():
                price = PRICE_MAP.get(item_name, 0.0)
                item_cost = price * qty
                total_cost += item_cost
                items_list.append(f"{item_name} x{qty}")
                spesa_items.append((item_name, qty))
        else:
            for item_name, qty in spesa_items:
                price = PRICE_MAP.get(item_name, 0.0)
                item_cost = price * qty
                total_cost += item_cost
                items_list.append(f"{item_name} x{qty}")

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

        # Prova ad addebitare: player bank or owner wallet
        if is_player_order:
            if not self.game.bank.spend(total_cost, f"Spesa ({delivery_fee:.2f}€ consegna)"):
                self.game.say_fede(
                    f"Saldo insufficiente ({self.game.bank.saldo:.2f}€). Servono {total_cost:.2f}€."
                )
                return False
        else:
            wallets = getattr(self.game, "person_wallets", {})
            balance = wallets.get(owner, 0.0)
            if balance < total_cost:
                return False
            wallets[owner] = round(balance - total_cost, 2)

        # Inizia delivery con ETA di 30 minuti di gioco (converted to real seconds)
        q = weighted_choice([(0.18, 0), (0.62, 1), (0.20, 2)])
        if is_player_order:
            self.game.delivery.reset()
            self.game.delivery.ordered_at_real = self.game.real_elapsed
            # exact 30 game minutes converted to real seconds (no jitter)
            self.game.delivery.eta_real = SPESA_DELIVERY_REAL_SECONDS
            self.game.delivery.ordered_at_game_min = (
                self.game.time.day * 1440.0
            ) + self.game.time.minutes
            self.game.delivery.eta_game_min = (
                SPESA_DELIVERY_REAL_SECONDS * GAME_MINUTES_PER_REAL_SECOND
            )
            self.game.delivery.food = (
                "Spesa (" + ", ".join(items_list[:3]) + ("..." if len(items_list) > 3 else "") + ")"
            )
            self.game.delivery.quality = q
            self.game.delivery.hot = False
            self.game.delivery.cost = total_cost
            self.game.delivery.active = True
            self.game.delivery.is_spesa = True  # Mark as spesa (grocery delivery)
            self.game.delivery.spesa_items = spesa_items
            self.game.delivery.spesa_current_index = 0

            # Svuota carrello
            self.game.spesa_cart.clear()

            self.game.say_fede(f"Ordinato! Totale: {total_cost:.2f}€. Arrivo in ~30 minuti.")
            return True
        else:
            # NPC owner-tagged spesa delivery
            d = DeliveryState()
            d.owner = owner
            d.active = True
            d.is_spesa = True
            d.food = (
                "Spesa (" + ", ".join(items_list[:3]) + ("..." if len(items_list) > 3 else "") + ")"
            )
            d.quality = q
            d.hot = False
            d.cost = total_cost
            d.spesa_items = spesa_items
            d.spesa_current_index = 0
            d.ordered_at_real = self.game.real_elapsed
            d.eta_real = SPESA_DELIVERY_REAL_SECONDS
            d.ordered_at_game_min = (self.game.time.day * 1440.0) + self.game.time.minutes
            d.eta_game_min = SPESA_DELIVERY_REAL_SECONDS * GAME_MINUTES_PER_REAL_SECOND
            if not hasattr(self.game, "pending_deliveries"):
                self.game.pending_deliveries = []
            self.game.pending_deliveries.append(d)
            # Clear cart only for player - NPC cart is not shared
            return True

    def update(self, state: "GameType", dt: float) -> list[Intent]:
        """Aggiorna lo stato della consegna attiva, emit Intent for state changes.

        Args:
            state: GameEngine state
            dt: Delta time in seconds (used for frustration rate calculations)

        Returns:
            List of Intent for delivery events
        """
        self.game = state  # Update reference
        intents: list[Intent] = []

        # Helper to process a single delivery-like object and emit intents
        def _process_delivery(d: DeliveryState) -> None:
            nonlocal intents
            if not d.active or d.picked_up or d.lost:
                return

            current_game_total = (self.game.time.day * 1440.0) + self.game.time.minutes

            def _elapsed_game_minutes_from(start_total: float) -> float:
                now = current_game_total
                if now < start_total:
                    # Handle weekly wrap (day modulo 7)
                    now += 7.0 * 1440.0
                return max(0.0, now - start_total)

            elapsed_game_since_order = _elapsed_game_minutes_from(
                getattr(d, "ordered_at_game_min", current_game_total)
            )
            elapsed_real_since_order = max(0.0, self.game.real_elapsed - d.ordered_at_real)
            elapsed_since_order = max(
                elapsed_game_since_order,
                elapsed_real_since_order * GAME_MINUTES_PER_REAL_SECOND,
            )

            # Frustrazione during waiting (if late)
            mean_wait_game_min = DELIVERY_MEAN_REAL_SECONDS * GAME_MINUTES_PER_REAL_SECOND
            if elapsed_since_order > mean_wait_game_min and not d.arrived:
                over = elapsed_since_order - mean_wait_game_min
                over_real_seconds = over / GAME_MINUTES_PER_REAL_SECOND
                rate = 0.010 if d.hot else 0.006
                frustrazione_delta = rate * over_real_seconds * 0.05
                if frustrazione_delta > 0:
                    intents.append(
                        Intent(
                            intent_type=IntentType.DELIVERY_TIMEOUT_FRUSTRATION,
                            payload={"frustrazione_delta": frustrazione_delta, "owner": d.owner},
                            source="system",
                            timestamp_game_min=(
                                self.game.time.minutes if hasattr(self.game, "time") else 0.0
                            ),
                        )
                    )

            # Check arrival
            if not d.arrived:
                eta_game_min = getattr(d, "eta_game_min", 0.0)
                if eta_game_min <= 0.0:
                    eta_game_min = d.eta_real * GAME_MINUTES_PER_REAL_SECOND

                if elapsed_since_order >= eta_game_min:
                    d.arrived = True
                    d.arrived_at_real = self.game.real_elapsed
                    d.arrived_at_game_min = current_game_total
                    intents.append(
                        Intent(
                            intent_type=IntentType.DELIVERY_ARRIVED,
                            payload={
                                "food_name": getattr(d, "food", "Cibo"),
                                "hot": d.hot,
                                "is_spesa": getattr(d, "is_spesa", False),
                                "owner": d.owner,
                                "nutrition": getattr(d, "nutrition", 0.0),
                                "quality": getattr(d, "quality", 1),
                            },
                            source="system",
                            timestamp_game_min=(
                                self.game.time.minutes if hasattr(self.game, "time") else 0.0
                            ),
                        )
                    )
                return

            # After arrival: frustration for waiting at door
            waiting_game_after_arrival = _elapsed_game_minutes_from(
                getattr(d, "arrived_at_game_min", current_game_total)
            )
            waiting_real_after_arrival = max(0.0, self.game.real_elapsed - d.arrived_at_real)
            waiting_after_arrival = max(
                waiting_game_after_arrival,
                waiting_real_after_arrival * GAME_MINUTES_PER_REAL_SECOND,
            )

            rate_after = 0.014 if d.hot else 0.007
            dt_real_seconds = dt / GAME_MINUTES_PER_REAL_SECOND
            frustrazione_delta_after = rate_after * dt_real_seconds
            if frustrazione_delta_after > 0:
                intents.append(
                    Intent(
                        intent_type=IntentType.DELIVERY_TIMEOUT_FRUSTRATION,
                        payload={"frustrazione_delta": frustrazione_delta_after, "owner": d.owner},
                        source="system",
                        timestamp_game_min=(
                            self.game.time.minutes if hasattr(self.game, "time") else 0.0
                        ),
                    )
                )

            # If waits too long, delivery lost
            delivery_wait_game_min = DELIVERY_WAIT_REAL_SECONDS * GAME_MINUTES_PER_REAL_SECOND
            if waiting_after_arrival >= delivery_wait_game_min:
                intents.append(
                    Intent(
                        intent_type=IntentType.DELIVERY_LOST,
                        payload={
                            "food_name": getattr(d, "food", "Cibo"),
                            "frustrazione": 0.45 if d.hot else 0.25,
                            "owner": d.owner,
                        },
                        source="system",
                        timestamp_game_min=(
                            self.game.time.minutes if hasattr(self.game, "time") else 0.0
                        ),
                    )
                )
                # Mark lost & inactive
                d.lost = True
                d.active = False

                # Owner-aware penalty: charge owner's wallet if present, otherwise nothing here
                if d.owner:
                    try:
                        wallets = getattr(self.game, "person_wallets", {})
                        owner_balance = wallets.get(d.owner, 0.0)
                        penalty = 5.0
                        if owner_balance >= penalty:
                            wallets[d.owner] = round(owner_balance - penalty, 2)
                            # Emit a popup for the owner if possible
                            if hasattr(self.game, "queue_popup"):
                                self.game.queue_popup(
                                    d.owner,
                                    [f"Ti hanno addebitato {penalty:.2f}€ per la consegna persa."],
                                )
                        else:
                            # Owner cannot pay penalty: just notify
                            if hasattr(self.game, "queue_popup"):
                                self.game.queue_popup(
                                    d.owner, ["Consegna persa. Non ho abbastanza soldi."]
                                )
                    except Exception as e:
                        # Log unexpected errors when charging owner for lost delivery
                        try:
                            import logging

                            logger = logging.getLogger(__name__)
                            logger.exception(
                                "Failed charging owner for lost delivery %s: %s",
                                getattr(d, "owner", None),
                                e,
                                exc_info=True,
                            )
                        except Exception as e2:
                            logger.debug(
                                "Fallback logging failed while charging owner for lost delivery: %s",
                                e2,
                                exc_info=True,
                            )

        # Process player delivery first (legacy single delivery)
        _process_delivery(self.game.delivery)

        # Process pending owner-tagged deliveries
        pending = getattr(self.game, "pending_deliveries", [])[:]
        for d in pending:
            _process_delivery(d)

        # Cleanup completed pending deliveries
        if hasattr(self.game, "pending_deliveries"):
            self.game.pending_deliveries = [
                d for d in self.game.pending_deliveries if not (d.picked_up or d.lost)
            ]

        return intents

    def update_delivery(self, dt: float) -> None:
        """DEPRECATED: Use update(state, dt) instead. Aggiorna lo stato della consegna attiva."""
        # Kept for backwards compatibility
        if hasattr(self, "game"):
            self.update(self.game, dt)

    def miss_delivery_due_to_sleep(self) -> None:
        """Gestisce consegna persa perché il PG dormiva."""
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
        """Gestisce timeout della consegna alla porta."""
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
