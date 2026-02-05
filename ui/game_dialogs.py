"""Game UI Dialogs and Menu Manager - Extracted from main.Game for modularity.

This module contains all dialogue composition, menu building, and UI interaction
methods previously in the Game class. It handles:
- Menu rendering and selection
- Dialogue building and presentation
- Lottery, lottery stats, and TV show interfaces
- Recipe and inventory management UIs

Responsibility: Pure UI composition, no game state mutations beyond
tracking menu selection state.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game_protocol import GameProtocol


class GameDialogManager:
    """Manages all game UI dialogs and menus.

    Extracted from Game class to reduce main.py complexity.
    Handles dialog composition without mutating core game state.
    """

    def __init__(self, game: "GameProtocol") -> None:
        """Initialize dialog manager with game reference.

        Args:
            game: The Game instance for state access
        """
        self.game = game

    # ===== PLACEHOLDER: Methods to extract from Game =====
    # These will be populated with:
    # - open_* methods (14 methods)
    # - show_* methods (5 methods)
    # - lottery_* methods (7 methods)
    # - Recipe and inventory UI methods

    def open_inventory_menu(self) -> None:
        """Open inventory display menu. [TODO: Extract from Game.open_inventory_menu]"""
        pass

    def open_lottery_stats(self) -> None:
        """Open lottery statistics view. [TODO: Extract from Game.open_lottery_stats]"""
        pass

    def show_recipes_menu(self) -> None:
        """Display recipes menu. [TODO: Extract from Game.show_recipes_menu]"""
        pass

    def show_tv_lotto_channel(self) -> None:
        """Display lottery draw broadcast. [TODO: Extract from Game.show_tv_lotto_channel]"""
        pass

    # NOTE: Full implementation deferred - this is a placeholder
    # for the refactoring roadmap. These ~26 UI methods should be
    # systematically moved from Game class here.
