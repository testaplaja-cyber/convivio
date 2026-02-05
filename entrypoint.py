"""
Entrypoint for CONVIVIO Game.

Centralizes side-effect-heavy imports (pygame, logging config) and game bootstrap
to allow clean imports of main.py in test/CI environments.

Usage:
    python entrypoint.py
"""

import logging
import sys


def bootstrap_pygame() -> None:
    """Initialize pygame and suppress warnings if running headless (CI/tests)."""
    try:
        # Set dummy video/audio drivers if needed (for CI/headless environments)
        import os

        import pygame

        if os.environ.get("SDL_VIDEODRIVER") == "dummy":
            pygame.display.init()
        elif not pygame.get_init():
            pygame.init()
    except Exception as e:
        logging.warning("Failed to initialize pygame: %s. Continuing without graphics.", e)


def bootstrap_logging() -> None:
    """Configure unified logging for the entire application."""
    import logger as logcfg

    logcfg.configure_python_logging()


def bootstrap_game(selected_level: int = 3) -> None:
    """Initialize and run the game.

    Args:
        selected_level: Game difficulty level (1-10), default 3.
    """
    # Import after pygame is initialized
    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        pass

    logger = logging.getLogger(__name__)
    logger.info("Bootstrap: Starting CONVIVIO Game with level %d", selected_level)

    try:
        from main import Game as ConcreteGame

        game = ConcreteGame(selected_level)
        game.run()
    except KeyboardInterrupt:
        logger.info("Game interrupted by user")
    except Exception as e:
        logger.exception("Game failed with exception: %s", e)
        raise


def main() -> None:
    """Main entry point for the game."""
    # Phase 1: Configure logging (safe, no side-effects to import)
    bootstrap_logging()

    logger = logging.getLogger(__name__)
    logger.info("Entrypoint: Starting CONVIVIO")

    # Phase 2: Initialize pygame (heavy side-effects)
    bootstrap_pygame()

    # Phase 3: Create and run game
    try:
        bootstrap_game(selected_level=3)
    except Exception as e:
        logger.critical("Fatal error during bootstrap: %s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
