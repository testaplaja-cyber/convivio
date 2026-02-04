from typing import Any

import pygame


def render_pause(game: Any) -> None:
    """Render pause overlay and menu when `game.paused` is True."""
    if not getattr(game, "paused", False):
        return

    overlay = pygame.Surface((game.W, game.H))
    overlay.set_alpha(100)
    overlay.fill((0, 0, 0))
    game.screen.blit(overlay, (0, 0))

    pause_text = game.big.render("PAUSA", True, (255, 255, 255))
    pause_rect = pause_text.get_rect(center=(game.W // 2, game.H // 2 - 120))
    game.screen.blit(pause_text, pause_rect)

    info_text = game.font.render(f"Meteo: {game.weather.kind}", True, (200, 200, 200))
    info_rect = info_text.get_rect(center=(game.W // 2, game.H // 2 - 40))
    game.screen.blit(info_text, info_rect)

    options = ["Riprendi", "Relazioni", "Statistiche", "Esci dal gioco"]
    for i, opt in enumerate(options):
        color = (255, 255, 100) if i == getattr(game, "pause_sel", 0) else (200, 200, 200)
        opt_text = game.font.render(opt, True, color)
        opt_rect = opt_text.get_rect(center=(game.W // 2, game.H // 2 + 40 + i * 40))
        game.screen.blit(opt_text, opt_rect)
