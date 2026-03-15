"""Intent router: converts Intent objects to state mutations.

This is the heart of the refactoring: a single place where all
game actions are applied.

Intent → apply_intent() → state mutation
"""

import logging
from typing import Any

from config.constants import DAILY_MEALS_REQUIRED
from models.intents import Intent, IntentType

logger = logging.getLogger(__name__)


class IntentRouter:
    """Routes Intent objects to appropriate handlers.

    Attributes:
        game: Reference to Game instance for delegation
    """

    def __init__(self, game: Any):
        """Initialize intent router.

        Args:
            game: Reference to Game instance
        """
        self.game = game

    def apply(self, intent: Intent) -> None:
        """Apply a single intent to game state.

        Routes intent to appropriate handler based on intent_type.

        Args:
            intent: Intent object to apply
        """
        if intent is None:
            return

        intent_type = intent.intent_type
        payload = intent.payload

        # ========================================================
        # PHONE / UI INTENTS
        # ========================================================
        if intent_type == IntentType.PHONE_OPEN:
            if hasattr(self.game, "open_phone"):
                self.game.open_phone()

        elif intent_type == IntentType.PHONE_CLOSE:
            # Close phone UI
            pass

        # ========================================================
        # DELIVERY INTENTS
        # ========================================================
        elif intent_type == IntentType.DELIVERY_ORDER:
            selection = payload.get("selection")
            if hasattr(self.game, "start_delivery"):
                self.game.start_delivery(selection)

        elif intent_type == IntentType.DELIVERY_SPESA_START:
            if hasattr(self.game, "start_spesa_delivery"):
                self.game.start_spesa_delivery()

        elif intent_type == IntentType.DELIVERY_PICKUP:
            if hasattr(self.game, "_pickup_delivery_to_eat_or_store"):
                self.game._pickup_delivery_to_eat_or_store()

        # ========================================================
        # COOKING INTENTS
        # ========================================================
        elif intent_type == IntentType.COOKING_COOK_RECIPE:
            recipe_name = payload.get("recipe_name")
            if hasattr(self.game, "_cook_recipe"):
                self.game._cook_recipe(recipe_name)

        elif intent_type == IntentType.COOKING_EAT_FOOD:
            item_idx = payload.get("item_idx", 0)
            if hasattr(self.game, "fede") and hasattr(self.game.fede, "inventory"):
                if 0 <= item_idx < len(self.game.fede.inventory):
                    item = self.game.fede.inventory[item_idx]
                    if hasattr(self.game, "_eat_food_item"):
                        self.game._eat_food_item(item)

        elif intent_type == IntentType.COOKING_PROGRESS:
            # Phase 7E: Handle cooking dirt accumulation
            # (State already mutated by system, just log if needed)
            pass

        elif intent_type == IntentType.COOKING_READY:
            # Phase 7E: Handle food ready popup
            item_name = payload.get("item_name", "Cibo")
            popup_msg = payload.get("popup_msg", f"{item_name} è pronto!")

            if hasattr(self.game, "dialogue"):
                self.game.dialogue.close()

            if hasattr(self.game, "queue_popup"):
                from models import Choice

                self.game.queue_popup(
                    "Piano Cottura",
                    [
                        self.game.fede.voice(popup_msg),
                        "Cosa faccio?",
                    ],
                    [
                        Choice("Mangia adesso", "COOKING_EAT_NOW"),
                        Choice("Metti in frigo", "COOKING_PUT_FRIDGE"),
                    ],
                )

        elif intent_type == IntentType.COOKING_BURNED:
            # Phase 7E: Handle food burned popup
            popup_msg = payload.get("popup_msg", "Oh no! Ho bruciato il piatto!")
            item_name = payload.get("item_name", "Cibo")

            if hasattr(self.game, "dialogue"):
                self.game.dialogue.close()

            if hasattr(self.game, "queue_popup"):
                self.game.queue_popup(
                    "Piano Cottura",
                    [self.game.fede.voice(popup_msg)],
                )

            # Create burnt food item
            if hasattr(self.game, "fede"):
                from models import FoodItem

                burnt_item = FoodItem(
                    name=f"{item_name} bruciato",
                    nutrition=0.0,
                    created_game_min=self.game.time.minutes if hasattr(self.game, "time") else 0,
                    base_quality=0,
                    source="cooked",
                    stored_in_fridge=False,
                    correct_storage="trash",
                    correct_ingredients=False,
                    is_raw=False,
                )
                self.game.fede.inventory.append(burnt_item)

            # End cooking
            if hasattr(self.game, "cooking"):
                self.game.cooking.is_cooking = False
                if hasattr(self.game.cooking, "_ready_popup_shown"):
                    delattr(self.game.cooking, "_ready_popup_shown")
                if hasattr(self.game.cooking, "_pop_up_burnt_shown"):
                    delattr(self.game.cooking, "_pop_up_burnt_shown")

        # ========================================================
        # ECONOMY INTENTS
        # ========================================================
        elif intent_type == IntentType.ECONOMY_SPEND:
            amount = payload.get("amount", 0.0)
            reason = payload.get("reason", "")
            if hasattr(self.game, "bank") and hasattr(self.game.bank, "spend"):
                self.game.bank.spend(amount, reason)

        elif intent_type == IntentType.ECONOMY_EARN:
            amount = payload.get("amount", 0.0)
            reason = payload.get("reason", "")
            if hasattr(self.game, "bank") and hasattr(self.game.bank, "earn"):
                self.game.bank.earn(amount, reason)

        # ========================================================
        # HOUSE INTENTS
        # ========================================================
        elif intent_type == IntentType.HOUSE_CLEAN_TABLE:
            if hasattr(self.game, "house") and hasattr(self.game.house, "clean_table"):
                self.game.house.clean_table()

        elif intent_type == IntentType.HOUSE_UPDATE_TABLE_DIRT:
            # Phase 7C: Handle table dirt updates
            frustrazione_delta = payload.get("frustrazione_delta", 0.0)
            popup_msg = payload.get("popup_msg")

            if hasattr(self.game, "fede") and frustrazione_delta > 0:
                self.game.fede.add_frustrazione(frustrazione_delta)

            if popup_msg and hasattr(self.game, "queue_popup"):
                self.game.queue_popup("Federica", [self.game.fede.voice(popup_msg)])

        elif intent_type == IntentType.HOUSE_UPDATE_WINDOW_DIRT:
            # Phase 7C: Handle window dirt accumulation
            dirt_delta = payload.get("dirt_delta", 0.0)

            if hasattr(self.game, "window"):
                from models import clamp

                self.game.window.dirt = clamp(self.game.window.dirt + dirt_delta, 0.0, 1.0)

        # ========================================================
        # NEEDS INTENTS (Phase 7D)
        # ========================================================
        elif intent_type == IntentType.NEEDS_UPDATE_PASSIVE:
            hygiene_delta = payload.get("hygiene_delta", 0.0)
            bathroom_delta = payload.get("bathroom_delta", 0.0)
            frustrazione_delta = payload.get("frustrazione_delta", 0.0)

            if hasattr(self.game, "fede"):
                from models import clamp

                self.game.fede.needs.hygiene_today = clamp(
                    self.game.fede.needs.hygiene_today + hygiene_delta, 0.0, 1.0
                )
                self.game.fede.needs.bathroom_today = clamp(
                    self.game.fede.needs.bathroom_today + bathroom_delta, 0.0, 1.0
                )
                self.game.fede.add_frustrazione(frustrazione_delta)

            # Apply timed effects (estimated dt_game_minutes)
            if hasattr(self.game, "apply_timed_effects"):
                dt_game_minutes = abs(hygiene_delta / 0.00055) if hygiene_delta != 0 else 0.005
                self.game.apply_timed_effects(dt_game_minutes)

        elif intent_type == IntentType.NEEDS_CRITICAL_SPIKE:
            frustrazione = payload.get("frustrazione", 0.0)
            popup_msg = payload.get("popup_msg")
            rare_flag = payload.get("rare_flag")

            if hasattr(self.game, "rare") and rare_flag:
                self.game.rare.mark(rare_flag)

            if hasattr(self.game, "fede") and frustrazione > 0:
                self.game.fede.add_frustrazione(frustrazione)

            if popup_msg and hasattr(self.game, "queue_popup"):
                self.game.queue_popup("Federica", [self.game.fede.voice(popup_msg)])

        # ========================================================
        # WEATHER INTENTS (Phase 7B)
        # ========================================================
        elif intent_type == IntentType.WEATHER_CHANGE:
            new_weather = payload.get("new_weather")
            next_change_min = payload.get("next_change_min")
            if hasattr(self.game, "weather"):
                self.game.weather.kind = new_weather
                self.game.weather.next_change_game_min = next_change_min

        # ========================================================
        # HEALTH INTENTS (Phase 7F)
        # ========================================================
        elif intent_type == IntentType.DISEASE_UPDATE:
            person_id = payload.get("person_id", 0)
            insoddisfazione_delta = payload.get("insoddisfazione_delta", 0.0)

            # Apply insoddisfazione to Federica if person_id is 0
            if person_id == 0 and hasattr(self.game, "fede"):
                self.game.fede.add_frustrazione(insoddisfazione_delta)

        elif intent_type == IntentType.DISEASE_CONTRACTED:
            popup_msg = payload.get("popup_msg", "Ho preso una malattia!")

            if popup_msg and hasattr(self.game, "queue_popup"):
                self.game.queue_popup("Salute", [self.game.fede.voice(popup_msg)])

        elif intent_type == IntentType.CONTAGION_OCCURRED:
            # Disease spread between household members
            # No direct state mutation needed - contagion already applied by health system
            # Just informational for now
            pass

        # ========================================================
        # NPC INTENTS (Phase 7G)
        # ========================================================
        elif intent_type == IntentType.NPC_MOVE:
            # NPC movement is purely visual - already updated by NPCSystem
            # Handler is here for completeness (no additional mutations needed)
            pass

        # ========================================================
        # DELIVERY INTENTS (Phase 7H)
        # ========================================================
        elif intent_type == IntentType.DELIVERY_ARRIVED:
            owner = payload.get("owner")
            is_spesa = payload.get("is_spesa", False)
            if owner:
                # Owner-targeted delivery: notify owner and label arrival clearly
                if is_spesa:
                    popup_msg = f"La spesa di {owner} è arrivata alla porta."
                else:
                    popup_msg = f"Il rider ha consegnato l'ordine per {owner}."

                if hasattr(self.game, "queue_popup"):
                    # Use owner as popup title so NPC-specific UI appears
                    self.game.queue_popup(owner, [popup_msg])

                # Mark pending delivery as picked up and apply nutrition to NPC state
                if hasattr(self.game, "pending_deliveries"):
                    for d in self.game.pending_deliveries:
                        if d.owner == owner and d.arrived and not d.picked_up:
                            # Transfer unpicked spesa items to owner's personal spesa storage
                            try:
                                if getattr(d, "is_spesa", False) and hasattr(
                                    self.game, "person_spesa"
                                ):
                                    owner_list = self.game.person_spesa.setdefault(owner, [])
                                    sp_items = getattr(d, "spesa_items", None)
                                    if sp_items:
                                        owner_list.extend(sp_items)
                            except Exception as e:
                                logger.warning(
                                    "Failed processing pending delivery spesa for %s: %s",
                                    owner,
                                    e,
                                    exc_info=True,
                                )

                            d.picked_up = True
                            d.active = False

                            # apply nutrition to NPCState if present
                            try:
                                npc_sys = getattr(self.game, "npc_system", None)
                                if npc_sys:
                                    npc_state = next(
                                        (
                                            n
                                            for n in npc_sys.npc_states
                                            if n.character.name == owner
                                        ),
                                        None,
                                    )
                                    if npc_state:
                                        npc_state.needs.meals_today = clamp(
                                            npc_state.needs.meals_today
                                            + payload.get("nutrition", 0.0) * 0.5,
                                            0.0,
                                            DAILY_MEALS_REQUIRED,
                                        )
                            except Exception as e:
                                logger.warning(
                                    "Failed applying nutrition to NPC %s: %s",
                                    owner,
                                    e,
                                    exc_info=True,
                                )
            else:
                # Player delivery: notify arrival and offer immediate pickup.
                if is_spesa:
                    popup_msg = "Driiin. È arrivata la spesa alla porta."
                else:
                    popup_msg = "Driiin. È arrivato il tuo ordine delivery."

                if hasattr(self.game, "queue_popup"):
                    from models import Choice

                    self.game.queue_popup(
                        "Citofono",
                        [popup_msg],
                        [
                            Choice("Vai alla porta", "DELIVERY_PICKUP"),
                            Choice("Dopo", "CLOSE"),
                        ],
                    )

        elif intent_type == IntentType.DELIVERY_LOST:
            owner = payload.get("owner")
            frustrazione = payload.get("frustrazione", 0.25)
            if owner:
                # Notify owner (NPC) about lost delivery with clearer message
                if hasattr(self.game, "queue_popup"):
                    self.game.queue_popup(owner, ["La tua consegna è andata persa."])
                # Increase NPC frustrazione if NPC exists
                try:
                    npc_sys = getattr(self.game, "npc_system", None)
                    if npc_sys:
                        npc_state = next(
                            (n for n in npc_sys.npc_states if n.character.name == owner), None
                        )
                        if npc_state and hasattr(npc_state, "needs"):
                            try:
                                npc_state.needs.add_frustrazione(frustrazione)
                            except Exception as e:
                                logger.exception(
                                    "Failed to add frustrazione on NPC %s, applying numeric fallback: %s",
                                    owner,
                                    e,
                                    exc_info=True,
                                )
                                try:
                                    npc_state.needs.frustrazione = max(
                                        0.0,
                                        getattr(npc_state.needs, "frustrazione", 0.0)
                                        + frustrazione,
                                    )
                                except Exception as e2:
                                    logger.exception(
                                        "Fallback assignment of frustrazione also failed for %s: %s",
                                        owner,
                                        e2,
                                        exc_info=True,
                                    )
                except Exception as e:
                    logger.warning(
                        "Failed handling DELIVERY_LOST for owner %s: %s",
                        owner,
                        e,
                        exc_info=True,
                    )
            else:
                if hasattr(self.game, "fede"):
                    self.game.fede.add_frustrazione(frustrazione)
                popup_msg = (
                    self.game.fede.voice("Me lo sono perso. Perfetto")
                    if hasattr(self.game, "fede")
                    else "Consegna persa"
                )
                if hasattr(self.game, "queue_popup"):
                    self.game.queue_popup("Federica", [popup_msg])

        elif intent_type == IntentType.DELIVERY_TIMEOUT_FRUSTRATION:
            frustrazione = payload.get("frustrazione_delta", 0.0)
            owner = payload.get("owner")
            if owner:
                try:
                    npc_sys = getattr(self.game, "npc_system", None)
                    if npc_sys:
                        npc_state = next(
                            (n for n in npc_sys.npc_states if n.character.name == owner), None
                        )
                        if npc_state and hasattr(npc_state, "needs"):
                            try:
                                npc_state.needs.add_frustrazione(frustrazione)
                            except Exception as e:
                                logger.exception(
                                    "Failed to add frustrazione on NPC %s, applying numeric fallback: %s",
                                    owner,
                                    e,
                                    exc_info=True,
                                )
                                try:
                                    npc_state.needs.frustrazione = max(
                                        0.0,
                                        getattr(npc_state.needs, "frustrazione", 0.0)
                                        + frustrazione,
                                    )
                                except Exception as e2:
                                    logger.exception(
                                        "Fallback assignment of frustrazione also failed for %s: %s",
                                        owner,
                                        e2,
                                        exc_info=True,
                                    )
                except Exception as e:
                    logger.warning(
                        "Failed handling DELIVERY_TIMEOUT_FRUSTRATION for owner %s: %s",
                        owner,
                        e,
                        exc_info=True,
                    )
            else:
                if hasattr(self.game, "fede"):
                    self.game.fede.add_frustrazione(frustrazione)

        elif intent_type == IntentType.LOTTERY_WINNINGS:
            amount = payload.get("amount", 0.0)
            if amount > 0 and hasattr(self.game, "bank"):
                self.game.bank.earn(amount, "Lotteria")

        # ========================================================
        # NEWS INTENTS (Phase 7J)
        # ========================================================
        elif intent_type == IntentType.NEWS_ARTICLE_GENERATED:
            # News articles don't affect state directly
            pass

        # ========================================================
        # AFFARI TUOI INTENTS (Phase 7K)
        # ========================================================
        elif intent_type == IntentType.AFFARI_TUOI_OFFER:
            # Offer events don't affect state directly
            pass

        # ========================================================
        # TIME INTENTS
        # ========================================================
        elif intent_type == IntentType.TIME_ADVANCE:
            game_minutes = payload.get("game_minutes", 0.0)
            if hasattr(self.game, "time"):
                self.game.time.minutes += game_minutes

        # TODO: Add more intent handlers as systems are standardized

    def apply_batch(self, intents: list[Intent]) -> None:
        """Apply multiple intents in sequence.

        Args:
            intents: List of Intent objects
        """
        for intent in intents:
            self.apply(intent)
