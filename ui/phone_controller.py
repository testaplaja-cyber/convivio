"""Phone UI Controller: manages all smartphone menu interactions.

This module handles:
- Menu navigation and state
- Intent generation for phone actions
- Delegation to Game methods (will be progressively refactored)

Refactoring Phase: Extracting UI from Game class.
"""

from dataclasses import dataclass
from typing import Any

import pygame

from models.intents import Intent, IntentType


@dataclass
class PhoneState:
    """Track phone UI state: which menu is open, selection, etc."""

    is_open: bool = False
    current_menu: str = "main"  # main, order, bank, news, lottery, etc.
    selection: int = 0
    spesa_cart_selection: int = 0  # Remember position in spesa menu


class PhoneController:
    """Manages smartphone UI and generates intents from user input.

    Current approach: Wrapper/delegate to Game methods.
    Will progressively convert to pure Intent-emitting.

    Attributes:
        state: Current phone UI state
        game: Reference to Game instance (for delegating UI calls)
    """

    def __init__(self, game: Any):
        """Initialize phone controller.

        Args:
            game: Reference to Game instance for delegation
        """
        self.state = PhoneState()
        self.game = game  # For delegation during transition

    def update(self, input_events: list, current_game_state: Any) -> list[Intent]:
        """Update phone UI based on input, return generated intents.

        This is the primary interface. Currently delegates to Game methods.

        Args:
            input_events: List of pygame events
            current_game_state: Current GameState (for read-only queries)

        Returns:
            List of Intent objects to apply
        """
        intents: list[Intent] = []

        for event in input_events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_p:
                intent = self.toggle_phone()
                if intent:
                    intents.append(intent)

            if event.key == pygame.K_ESCAPE and self.state.is_open:
                intent = self.toggle_phone()
                if intent:
                    intents.append(intent)

        return intents

    def render(self, surface: pygame.Surface, current_game_state: Any) -> None:
        """Render phone UI to surface.

        Currently delegated to Game.render_phone_ui().

        Args:
            surface: Pygame surface to render to
            current_game_state: Current GameState (for read-only data)
        """
        if hasattr(self.game, "menu_handler") and hasattr(
            self.game.menu_handler, "render_phone_ui"
        ):
            self.game.menu_handler.render_phone_ui(surface, current_game_state)
            return

        if not self.state.is_open:
            return

        overlay = pygame.Surface((surface.get_width(), surface.get_height()), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        surface.blit(overlay, (0, 0))

        font = getattr(self.game, "font", None)
        if font:
            title = font.render("Phone", True, (255, 255, 255))
            surface.blit(title, (20, 20))

    # ========================================================
    # DELEGATION METHODS (transition to Intent)
    # ========================================================
    # These methods will be progressively converted to return
    # Intent objects instead of calling Game.say()

    def open_main_menu(self) -> None:
        """Open main phone menu."""
        if hasattr(self.game, "open_phone"):
            self.game.open_phone()

    def open_order_menu(self) -> None:
        """Open food ordering menu."""
        if hasattr(self.game, "open_phone_order_menu"):
            self.game.open_phone_order_menu()

    def open_altro_menu(self) -> None:
        """Open 'Altro' (special items) menu."""
        if hasattr(self.game, "open_phone_altro_menu"):
            self.game.open_phone_altro_menu()

    def open_otro_menu(self) -> None:
        """Backward-compatible alias for open_altro_menu."""
        self.open_altro_menu()

    def open_spesa_menu(self) -> None:
        """Open grocery delivery menu."""
        if hasattr(self.game, "open_phone_spesa_menu"):
            self.game.open_phone_spesa_menu()

    def open_bank_menu(self) -> None:
        """Open bank/account menu."""
        if hasattr(self.game, "open_phone_bank"):
            self.game.open_phone_bank()

    def open_news_menu(self) -> None:
        """Open news menu."""
        if hasattr(self.game, "open_phone_news"):
            self.game.open_phone_news()

    def open_inventory_menu(self) -> None:
        """Open inventory menu."""
        if hasattr(self.game, "open_phone_inventory"):
            self.game.open_phone_inventory()

    def open_lottery_menu(self) -> None:
        """Open lottery menu."""
        if hasattr(self.game, "open_phone_lottery_menu"):
            self.game.open_phone_lottery_menu()

    def open_saves_menu(self) -> None:
        """Open save/load menu."""
        if hasattr(self.game, "open_phone_saves"):
            self.game.open_phone_saves()

    def show_recipes_menu(self) -> None:
        """Show cooking recipes menu."""
        if hasattr(self.game, "show_recipes_menu"):
            self.game.show_recipes_menu()

    def show_recipe_ingredients(self, recipe_name: str) -> None:
        """Show ingredients for a recipe."""
        if hasattr(self.game, "show_recipe_ingredients"):
            self.game.show_recipe_ingredients(recipe_name)

    def toggle_phone(self) -> Intent | None:
        """Toggle phone open/closed. Return intent if state changes."""
        self.state.is_open = not self.state.is_open
        if self.state.is_open:
            self.open_main_menu()
            return Intent(
                intent_type=IntentType.PHONE_OPEN,
                source="ui",
                timestamp_game_min=self.game.time.minutes if hasattr(self.game, "time") else 0.0,
            )
        else:
            return Intent(
                intent_type=IntentType.PHONE_CLOSE,
                source="ui",
                timestamp_game_min=self.game.time.minutes if hasattr(self.game, "time") else 0.0,
            )


# NOTE:
# This controller is a bridge class during refactoring.
# It will progressively:
# 1. Capture user input from dialogue choices
# 2. Generate Intent objects
# 3. Return intents to Game instead of mutating directly
# 4. Eliminate delegation to Game methods
#
# Timeline: Phase 3-5 of refactoring
