"""Cooking system for managing food preparation and recipes.

This module handles:
- Recipe validation and ingredient checking
- Ingredient consumption and counting
- Recipe and simple food cooking
- Food item evaluation and eating mechanics
- Recipe discovery from ingredient combinations

Extracted in FASE 9A from Game class for modularity.
"""

from typing import TYPE_CHECKING, TypedDict

from data_food import FOOD_STORAGE_LOCATIONS, INGREDIENT_NUTRITION, RECIPES
from models import FoodItem, Intent, calculate_recipe_nutrition
from models.intents import IntentType
from models.trait_effects import get_trait_effects

if TYPE_CHECKING:
    from game_protocol import GameProtocol


class CookingSystem:
    """Manages all cooking-related game logic."""

    # temporary selector state used by interactive recipe selection UI
    class RecipeSelectorState(TypedDict):
        recipe_name: str
        required_ingredients: list[tuple[str, int]]
        selected_ingredients: list[tuple[str, int]]
        current_idx: int

    _recipe_selector_state: RecipeSelectorState | None = None

    def __init__(self, game: "GameProtocol") -> None:
        """Initialize cooking system with game reference.

        Args:
            game: Game instance for state access
        """
        self.game = game

    def update(self, state: "GameProtocol", dt: float) -> list[Intent]:
        """Update cooking process state and emit intents.

        Args:
            state: Game state
            dt: Delta time in real seconds

        Returns:
            List of Intent (COOKING_PROGRESS, COOKING_READY, COOKING_BURNED)
        """

        intents: list[Intent] = []

        if not state.cooking.is_cooking:
            return intents

        # Update dirt accumulation like table/sink
        cooking_state = state.cooking.state()
        DIRT_TICK_REAL_SECONDS = 30.0

        if cooking_state == "CLEAN":
            state.cooking.dirt_tick_timer = DIRT_TICK_REAL_SECONDS
        else:
            state.cooking.dirt_tick_timer -= dt
            if state.cooking.dirt_tick_timer <= 0:
                state.cooking.dirt_tick_timer = DIRT_TICK_REAL_SECONDS
                state.cooking.add_dirt(1)

                # Emit progress intent
                intents.append(
                    Intent(
                        intent_type=IntentType.COOKING_PROGRESS,
                        payload={"dirt_delta": 1},
                        source="cooking_system",
                    )
                )

        # Calculate cooking elapsed time
        elapsed = state.time.minutes - state.cooking.start_time_game_min

        # Distinguish between recipes (30 min) and simple foods (10 min)
        if state.cooking.recipe_name:
            max_cook_time = 30.0
            burn_time = 40.0
        else:
            max_cook_time = 10.0
            burn_time = 20.0

        # Apply action_duration_mult trait effects (Atletico 0.85x, Multitasking 0.9x)
        duration_mult = get_trait_effects(state.fede.traits, "action_duration_mult")
        max_cook_time *= duration_mult
        burn_time *= duration_mult

        # Food ready
        if elapsed >= max_cook_time and elapsed < burn_time:
            # Emit ready intent when within ready window. Do not set one-time
            # flags here to keep behavior deterministic across direct and
            # registry-driven calls in tests; upstream systems should dedupe.
            # mypy: ensure cooking_item is present when is_cooking is True
            assert state.cooking.cooking_item is not None
            item_name = state.cooking.cooking_item.name

            intents.append(
                Intent(
                    intent_type=IntentType.COOKING_READY,
                    payload={
                        "item_name": item_name,
                        "popup_msg": f"{item_name} è pronto!",
                    },
                    source="cooking_system",
                )
            )

        # Food burned
        if elapsed >= burn_time:
            # Emit burned intent when past burn_time. Upstream handlers can
            # deduplicate if necessary.
            assert state.cooking.cooking_item is not None
            intents.append(
                Intent(
                    intent_type=IntentType.COOKING_BURNED,
                    payload={
                        "popup_msg": "Oh no! Ho bruciato il piatto! Devo buttarlo.",
                        "item_name": state.cooking.cooking_item.name,
                    },
                    source="cooking_system",
                )
            )

        return intents

    # DEPRECATED: update_cooking() - Removed Phase 7M Cleanup
    # Use update(state, dt) instead

    def food_relief(self, eff_quality: int, temp: str) -> float:
        """Calculate food satisfaction relief based on quality and temperature.

        Args:
            eff_quality: Effective quality level
            temp: Temperature ("caldo", "tiepido", "freddo")

        Returns:
            Frustration relief amount
        """
        base = 0.03 + (eff_quality * 0.018)
        if temp == "caldo":
            base += 0.020
        elif temp == "tiepido":
            base += 0.010
        from typing import cast

        mod = cast(dict[str, float], self.game._mods())
        return float(base * mod.get("food_relief_mult", 1.0))

    def count_ingredient(self, ingredient_name: str) -> int:
        """Count ingredient across fridge and pantry.

        Args:
            ingredient_name: Name of ingredient to count

        Returns:
            Total count across storage
        """
        count = 0
        for item in self.game.fridge.items:
            if item.name == ingredient_name:
                count += 1
        for item in self.game.pantry.items:
            if item.name == ingredient_name:
                count += 1
        return count

    def count_ingredient_in_inventory(self, ingredient_name: str) -> int:
        """Count ingredient in player inventory.

        Args:
            ingredient_name: Name of ingredient to count

        Returns:
            Count in inventory
        """
        count = 0
        for item in self.game.fede.inventory:
            if item.name == ingredient_name:
                count += 1
        return count

    def count_ingredient_in_storage(self, ingredient_name: str) -> int:
        """Alias for count_ingredient (fridge + pantry).

        Args:
            ingredient_name: Name of ingredient to count

        Returns:
            Count across storage
        """
        return self.count_ingredient(ingredient_name)

    def can_cook_with_inventory(self, recipe_name: str) -> bool:
        """Check if recipe ingredients are available in inventory.

        Args:
            recipe_name: Name of recipe to check

        Returns:
            True if all ingredients available in inventory
        """
        if recipe_name not in RECIPES:
            return False

        ingredients, _, _ = RECIPES[recipe_name]
        for ing_name, qty_needed in ingredients:
            qty_have = self.count_ingredient_in_inventory(ing_name)
            if qty_have < qty_needed:
                return False
        return True

    def get_missing_ingredients(self, recipe_name: str) -> list[str]:
        """List ingredients missing for a recipe.

        Args:
            recipe_name: Name of recipe

        Returns:
            List of missing ingredients with quantities
        """
        if recipe_name not in RECIPES:
            return []

        ingredients, _, _ = RECIPES[recipe_name]
        missing = []
        for ing_name, qty_needed in ingredients:
            qty_have = self.count_ingredient_in_inventory(ing_name)
            if qty_have < qty_needed:
                missing.append(f"{ing_name} x{qty_needed - qty_have}")
        return missing

    def check_recipe_ingredients(self, recipe_name: str) -> bool:
        """Verify if available ingredients match recipe exactly.

        Args:
            recipe_name: Name of recipe

        Returns:
            True if ingredients are correct
        """
        if recipe_name not in RECIPES:
            return False

        recipe_ingredients, _, _ = RECIPES[recipe_name]
        # recipe_ing_names = {ing_name for ing_name, _ in recipe_ingredients}  # UNUSED

        available_ing_names = set()
        for item in self.game.fridge.items:
            if self.count_ingredient(item.name) > 0:
                available_ing_names.add(item.name)
        for item in self.game.pantry.items:
            if self.count_ingredient(item.name) > 0:
                available_ing_names.add(item.name)

        for ing_name, qty_needed in recipe_ingredients:
            if self.count_ingredient(ing_name) < qty_needed:
                return False

        return True

    def can_cook_recipe(self, recipe_name: str) -> bool:
        """Check if we have all ingredients to cook recipe.

        Args:
            recipe_name: Name of recipe

        Returns:
            True if all ingredients available in storage
        """
        if recipe_name not in RECIPES:
            return False
        ingredients, _, _ = RECIPES[recipe_name]
        for ing_name, qty_needed in ingredients:
            if self.count_ingredient(ing_name) < qty_needed:
                return False
        return True

    def consume_ingredients(self, recipe_name: str) -> bool:
        """Consume ingredients for recipe from storage.

        Args:
            recipe_name: Name of recipe

        Returns:
            True if ingredients successfully consumed
        """
        if recipe_name not in RECIPES:
            return False
        ingredients, _, _ = RECIPES[recipe_name]

        # Check we have everything first
        for ing_name, qty_needed in ingredients:
            if self.count_ingredient(ing_name) < qty_needed:
                return False

        # Consume from fridge first, then pantry
        for ing_name, qty_needed in ingredients:
            removed = 0
            for i in range(len(self.game.fridge.items) - 1, -1, -1):
                if removed >= qty_needed:
                    break
                if self.game.fridge.items[i].name == ing_name:
                    self.game.fridge.items.pop(i)
                    removed += 1
            if removed < qty_needed:
                for i in range(len(self.game.pantry.items) - 1, -1, -1):
                    if removed >= qty_needed:
                        break
                    if self.game.pantry.items[i].name == ing_name:
                        self.game.pantry.items.pop(i)
                        removed += 1

        return True

    def cook_recipe(self, recipe_name: str) -> None:
        """Start cooking a recipe (30 minute duration).

        Args:
            recipe_name: Name of recipe to cook
        """
        if not self.can_cook_recipe(recipe_name):
            self.game.say_fede("Non ho tutti gli ingredienti")
            return

        ingredients, _, _ = RECIPES[recipe_name]

        # Calculate nutrition: 60% of ingredients sum
        ingredients_nutrition_sum = 0.0
        for ing_name, qty_needed in ingredients:
            base_nutrition = INGREDIENT_NUTRITION.get(ing_name, 0.5)
            ingredients_nutrition_sum += base_nutrition * qty_needed

        nutrition = ingredients_nutrition_sum * 0.6

        correct_ingredients = self.check_recipe_ingredients(recipe_name)

        if not self.consume_ingredients(recipe_name):
            self.game.say_fede("Errore nel consumare gli ingredienti")
            return

        # Start cooking: 30 minutes
        self.game.cooking.is_cooking = True
        self.game.cooking.recipe_name = recipe_name
        self.game.cooking.start_time_game_min = self.game.time.minutes
        self.game.cooking.ready_to_pickup = False
        self.game.cooking.is_burned = False

        self.game.cooking.cooking_item = FoodItem(
            name=recipe_name,
            nutrition=nutrition,
            created_game_min=self.game.time.minutes,
            base_quality=1,
            source="cooked",
            stored_in_fridge=True,
            correct_storage="fridge",
            correct_ingredients=correct_ingredients,
        )

        self.game.fede.add_frustrazione(-0.05)
        self.game.say_fede(f"Ho iniziato a cucinare {recipe_name}. Saranno pronti tra 30 minuti.")

    def eat_food_item(self, item: FoodItem) -> None:
        """Eat a food item and update player state.

        Args:
            item: Food item to eat
        """
        if item.is_raw:
            self.game.say_fede("BLEAH! È crudo! Corro al gabinetto!")
            self.game.fede.add_frustrazione(0.25)
            self.game.time.minutes += 15
            self.game.fede.needs.bathroom_today = 1.0
            return

        # Play eat sound
        self.game.audio_manager.play("eat_food")

        qeff = item.effective_quality(self.game.time.minutes)
        temp = item.temperature(self.game.time.minutes)
        relief = self.food_relief(qeff, temp)

        # Applica modificatore qualità al nutrimento
        # Qualità bassa (0) = -35%, media (1) = -4%, alta (2) = +8%
        quality_nutrition_mod = {0: 0.65, 1: 0.96, 2: 1.08}
        nutrition_with_quality = item.nutrition * quality_nutrition_mod.get(qeff, 1.0)

        self.game.fede.add_meal(nutrition_with_quality)
        self.game.house.add_dirt(1)

        # TRAIT EFFECTS: Apply cooking quality modifiers
        quality_bonus = 0.0
        quality_msg = ""
        if item.source == "cooked":
            # Get trait modifiers if player has Gourmet or similar
            cooking_bonus_mult = 1.0
            low_quality_mult = 1.0

            if hasattr(self.game, "fede") and hasattr(self.game.fede, "traits"):
                cooking_bonus_mult = get_trait_effects(
                    self.game.fede.traits, "cooking_quality_bonus"
                )
                low_quality_mult = get_trait_effects(self.game.fede.traits, "low_quality_penalty")

            if item.correct_ingredients:
                quality_bonus = 0.05 * cooking_bonus_mult  # Gourmet: 0.05 * 1.5 = 0.075
                quality_msg = " Delizioso!"
            else:
                quality_bonus = -0.10 * low_quality_mult  # Gourmet: -0.10 * 2.0 = -0.20
                quality_msg = " Non è venuto bene..."

        cold_penalty = 0.0
        if item.is_hot and temp == "freddo":
            cold_penalty = 0.05
            self.game.fede.add_frustrazione(cold_penalty)

        self.game.fede.add_frustrazione(-(relief + quality_bonus))

        if temp == "caldo":
            self.game.say_fede(f"Mangio {item.name.lower()}. Caldo. E si sente{quality_msg}")
        elif temp == "tiepido":
            self.game.say_fede(f"Mangio {item.name.lower()}. Tiepido. Non mi offendo{quality_msg}")
        else:
            if item.is_hot:
                self.game.say_fede(
                    f"Mangio {item.name.lower()}. Doveva essere caldo. Ora è freddo{quality_msg}"
                )
            else:
                self.game.say_fede(f"Mangio {item.name.lower()}. Freddo. Va bene così{quality_msg}")

    def cook_pan_item(self, ingredient_name: str) -> None:
        """Cook a single ingredient in pan (simple cooking).

        Args:
            ingredient_name: Name of ingredient to cook
        """
        count = self.count_ingredient_in_storage(ingredient_name)
        if count <= 0:
            self.game.say_fede(f"Non ho {ingredient_name}")
            return

        if self.game.cooking.is_cooking:
            self.game.say_fede("Il piano cottura è già in uso!")
            return

        cookable = ["Pollo", "Carne Bovina", "Uova (6)"]
        if ingredient_name not in cookable:
            self.game.say_fede(f"Non puoi cucinare {ingredient_name} così")
            return

        consumed = False
        for i in range(len(self.game.fridge.items) - 1, -1, -1):
            if self.game.fridge.items[i].name == ingredient_name:
                self.game.fridge.items.pop(i)
                consumed = True
                break
        if not consumed:
            for i in range(len(self.game.pantry.items) - 1, -1, -1):
                if self.game.pantry.items[i].name == ingredient_name:
                    self.game.pantry.items.pop(i)
                    consumed = True
                    break

        if not consumed:
            self.game.say_fede(f"Non riesco a trovare {ingredient_name}")
            return

        nutrition = INGREDIENT_NUTRITION.get(ingredient_name, 0.5)
        cooked_item = FoodItem(
            name=ingredient_name,
            nutrition=nutrition * 1.3,
            created_game_min=self.game.time.minutes,
            base_quality=1,
            source="cooked",
            stored_in_fridge=True,
            correct_storage="fridge",
            correct_ingredients=True,
            is_raw=False,
            is_hot=True,
        )

        self.game.cooking.is_cooking = True
        self.game.cooking.recipe_name = None
        self.game.cooking.start_time_game_min = self.game.time.minutes
        self.game.cooking.cooking_item = cooked_item

        self.game.say_fede(f"Ho messo {ingredient_name} in cottura. Torno tra 10 minuti")

    def cook_on_stove(self, recipe_name: str) -> None:
        """Cook a recipe from inventory (instant cooking).

        Args:
            recipe_name: Name of recipe to cook
        """
        if recipe_name not in RECIPES:
            self.game.say_fede("Ricetta non trovata")
            return

        ingredients, _, cook_time = RECIPES[recipe_name]

        if not self.can_cook_with_inventory(recipe_name):
            missing = self.get_missing_ingredients(recipe_name)
            missing_str = ", ".join(missing)
            self.game.say_fede(f"Non puoi :( Mancano: {missing_str}")
            return

        # Consume from inventory
        for ing_name, qty_needed in ingredients:
            consumed = 0
            for i in range(len(self.game.fede.inventory) - 1, -1, -1):
                if consumed >= qty_needed:
                    break
                if self.game.fede.inventory[i].name == ing_name:
                    self.game.fede.inventory.pop(i)
                    consumed += 1

        nutrition = calculate_recipe_nutrition(recipe_name)
        cooked_name = recipe_name
        if recipe_name not in ["Insalata"]:
            if recipe_name.endswith("a"):
                cooked_name = f"{recipe_name} cotta"
            else:
                cooked_name = f"{recipe_name} cotto"

        cooked_item = FoodItem(
            name=cooked_name,
            nutrition=nutrition,
            created_game_min=self.game.time.minutes,
            base_quality=1,
            source="cooked",
            stored_in_fridge=True,
            correct_storage="fridge",
            correct_ingredients=True,
            is_raw=False,
            is_hot=True,
        )

        self.game.fridge.items.insert(0, cooked_item)
        self.game.fede.add_meal(nutrition)
        self.game.fede.add_frustrazione(-0.15)
        self.game.say_fede(f"Ho cucinato {cooked_name} e l'ho messo in frigo")

    def recipe_ingredients_selector(self, recipe_name: str) -> None:
        """Mini-game: select ingredients for unknown recipe.

        Args:
            recipe_name: Name of recipe being learned
        """
        if recipe_name not in RECIPES:
            self.game.say_fede("Ricetta non trovata")
            return

        if not hasattr(self, "_recipe_selector_state"):
            ingredients, _, _ = RECIPES[recipe_name]
            self._recipe_selector_state = {
                "recipe_name": recipe_name,
                "required_ingredients": list(ingredients),
                "selected_ingredients": [],
                "current_idx": 0,
            }

        state = self._recipe_selector_state
        assert state is not None

        if state["current_idx"] >= len(state["required_ingredients"]):
            selected_names = {ing[0] for ing in state["selected_ingredients"]}
            required_names = {ing[0] for ing in state["required_ingredients"]}
            correct = selected_names == required_names

            self.cook_with_selected_ingredients(recipe_name, state["selected_ingredients"], correct)
            del self._recipe_selector_state
            return

        ing_name, qty_needed = state["required_ingredients"][state["current_idx"]]
        available = self.count_ingredient(ing_name)

        lines = [
            self.game.fede.voice(f"Seleziono {ing_name} per {recipe_name}"),
            f"Ne ho: {available} | Ne serve: {qty_needed}",
        ]

        choices = []
        if available >= qty_needed:
            from models import Choice

            choices.append(
                Choice(
                    f"Uso questo ({available})",
                    "RECIPE_SELECT_ING",
                    (recipe_name, ing_name, qty_needed),
                )
            )
        else:
            lines.append(self.game.fede.voice(f"Manca {qty_needed - available}..."))
            from models import Choice

            choices.append(Choice("Non ho abbastanza", "CLOSE"))

        from models import Choice

        choices.append(Choice("Annulla ricetta", "CLOSE"))

        self.game.say("Scegli ingredienti", lines, choices)

    def cook_with_selected_ingredients(
        self,
        recipe_name: str,
        selected_ingredients: list[tuple[str, int]],
        correct: bool,
    ) -> None:
        """Cook recipe with manually selected ingredients.

        Args:
            recipe_name: Name of recipe
            selected_ingredients: List of (ingredient, quantity) tuples
            correct: True if ingredient selection is correct
        """
        ingredients, _, cook_time = RECIPES[recipe_name]
        nutrition = calculate_recipe_nutrition(recipe_name)

        if not self.consume_ingredients(recipe_name):
            self.game.say_fede("Errore nel consumare gli ingredienti")
            return

        self.game.time.minutes += cook_time
        self.game.fede.add_frustrazione(-0.05)

        cooked_item = FoodItem(
            name=recipe_name,
            nutrition=nutrition,
            created_game_min=self.game.time.minutes,
            base_quality=1,
            source="cooked",
            stored_in_fridge=True,
            correct_storage="fridge",
            correct_ingredients=correct,
        )

        self.game.fridge.items.insert(0, cooked_item)

        if correct:
            self.game.say_fede(f"Ho cucinato {recipe_name}. Credo che sia venuto bene!")
        else:
            self.game.say_fede(f"Ho cucinato {recipe_name}. Speriamo vada bene...")

        self.game.dialogue.close()
        self.check_and_discover_recipes_from_ingredients(selected_ingredients)

    def check_and_discover_recipes_from_ingredients(
        self, ingredients_used: list[tuple[str, int]]
    ) -> None:
        """Discover recipes by mixing ingredients (DISABLED - no auto-teach).

        Args:
            ingredients_used: List of (ingredient, quantity) tuples used
        """
        # Design change: no auto-discovery from mixing ingredients
        # Recipes must be learned from TV cooking show or other explicit sources
        return None

    def organize_spesa_minigame(self) -> None:
        """Mini-game: organize grocery delivery items into storage."""
        if self.game.delivery.spesa_current_index == 0:
            self.game.queue_popup("Porta", [self.game.fede.voice("Il rider se ne va.")])
            self.game.delivery.picked_up = True
            self.game.delivery.active = False

        if self.game.delivery.spesa_current_index >= len(self.game.delivery.spesa_items):
            self.game.say_fede("Perfetto! Ho organizzato tutto.")
            return

        item_name, qty = self.game.delivery.spesa_items[self.game.delivery.spesa_current_index]
        correct_storage = FOOD_STORAGE_LOCATIONS.get(item_name, "fridge")

        lines = [
            self.game.fede.voice(f"Dove metto {item_name}?"),
        ]

        wrong_count = self.game.delivery.spesa_wrong_placements.get(item_name, 0)
        if wrong_count >= 2:
            if correct_storage == "fridge":
                lines.append(self.game.fede.voice("(Questo dovrebbe stare al freddo...)"))
            else:
                lines.append(
                    self.game.fede.voice("(Questo preferisce un luogo fresco e asciutto...)")
                )

        from models import Choice

        choices = [
            Choice("In frigo", "SPESA_STORE_ITEM", (item_name, qty, "fridge")),
            Choice("In dispensa", "SPESA_STORE_ITEM", (item_name, qty, "pantry")),
            Choice("Non ora", "CLOSE"),
        ]
        self.game.say("Organizza spesa", lines, choices)
