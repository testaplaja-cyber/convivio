from typing import Any


def render_social_menu(game: Any) -> None:
    """Render the social menu overlay if present on the game object."""
    if not hasattr(game, "social_menu"):
        return
    try:
        game.social_menu.render(game.screen, game.W, game.H)
    except Exception:
        # Defensive: do not crash rendering if social menu misbehaves
        return
