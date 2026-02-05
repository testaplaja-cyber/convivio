from collections.abc import Iterable
from typing import Any

import pygame

from config import DIM, MUTED, PANEL, TEXT
from models.game_events import Choice


def say(game: Any, title: str, lines: list[str], choices: list[Choice] | None = None) -> None:
    """Display a dialogue window using the game's dialogue component."""
    if choices is None:
        choices = [Choice("Chiudi", "CLOSE")]
    game.dialogue.show(title, lines, choices)


def say_fede(game: Any, raw: str, choices: list[Choice] | None = None) -> None:
    """Federica speaks via dialogue UI."""
    say(game, "Federica", [game.fede.voice(raw)], choices)


def queue_popup(
    game: Any, title: str, lines: Iterable[str], choices: list[Choice] | None = None
) -> None:
    """Queue a popup dialogue to be rendered once dialogue is idle."""
    if choices is None:
        choices = [Choice("Chiudi", "CLOSE")]
    game.popup_queue.append((title, list(lines), list(choices)))


def pump_popups(game: Any) -> None:
    """Render the next queued popup if the dialogue window is closed."""
    if game.dialogue.open:
        return
    if game.popup_queue:
        title, lines, choices = game.popup_queue.pop(0)
        say(game, title, lines, choices)


def render_dialogue(game: Any) -> None:
    """Render the game's dialogue box (title, lines, choices) with alpha blending.

    This mirrors the previous inline implementation in `main.py` and uses
    `game.dialogue`, `game.font`, `game.big`, and `game.screen`.
    """
    if not game.dialogue.open:
        return

    # Calculate sizes and box
    num_choices = len(game.dialogue.choices)
    choices_height = num_choices * 24 + 20
    lines_height = len(game.dialogue.lines) * 24 + 50
    min_box_height = lines_height + choices_height + 20
    box_height = max(240, min(min_box_height, game.H - 80))
    box = pygame.Rect(20, game.H - box_height, game.W - 40, box_height)

    dialogue_surface = pygame.Surface((game.W - 40, box_height))
    dialogue_surface.fill(PANEL)
    dialogue_surface.set_alpha(game.dialogue.alpha)
    game.screen.blit(dialogue_surface, (20, game.H - box_height))

    pygame.draw.rect(game.screen, (220, 220, 225), box, 2)

    title_text = game.big.render(game.dialogue.title, True, TEXT)
    title_text.set_alpha(game.dialogue.alpha)
    game.screen.blit(title_text, (box.x + 16, box.y + 14))

    for i, line in enumerate(game.dialogue.lines):
        line_text = game.font.render(line, True, TEXT)
        line_text.set_alpha(game.dialogue.alpha)
        game.screen.blit(line_text, (box.x + 16, box.y + 56 + i * 24))

    choices_start_y = box.y + 56 + len(game.dialogue.lines) * 24 + 10
    for i, ch in enumerate(game.dialogue.choices):
        choice_y = choices_start_y + i * 24
        if choice_y + 24 > box.y + box_height:
            break

        selected = i == game.dialogue.sel
        if ch.disabled:
            col = DIM if not selected else MUTED
            label = f"{ch.label} [{ch.reason}]" if ch.reason else ch.label
        else:
            col = (255, 255, 255) if selected else MUTED
            label = ch.label

        choice_text = game.font.render(label, True, col)
        choice_text.set_alpha(game.dialogue.alpha)
        game.screen.blit(choice_text, (box.x + 16, choice_y))


def render_tooltip(game: Any, object_tooltips: dict[str, str]) -> None:
    """Render tooltip near mouse cursor when applicable."""
    if not (game.tooltip_object_id and game.tooltip_alpha > 0):
        return

    tooltip_text = object_tooltips.get(game.tooltip_object_id, "")
    if not tooltip_text:
        return

    tt_surface = game.font.render(tooltip_text, True, (255, 255, 200))
    tt_surface.set_alpha(game.tooltip_alpha)

    mouse_x, mouse_y = pygame.mouse.get_pos()

    tt_bg = pygame.Surface((tt_surface.get_width() + 12, tt_surface.get_height() + 8))
    tt_bg.fill((40, 40, 40))
    tt_bg.set_alpha(game.tooltip_alpha)

    tt_x = max(0, min(mouse_x + 15, game.W - tt_bg.get_width() - 5))
    tt_y = max(0, min(mouse_y + 15, game.H - tt_bg.get_height() - 5))

    game.screen.blit(tt_bg, (tt_x, tt_y))
    game.screen.blit(tt_surface, (tt_x + 6, tt_y + 4))
