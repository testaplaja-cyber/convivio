from typing import TYPE_CHECKING, Any, cast

import pygame

if TYPE_CHECKING:
    from main_types import (
        NearbyCandidate,
        NearbyItemCandidate,
        NearbyNPCCandidate,
        NearbyObjectCandidate,
    )

from models.game_events import Choice


def update_dialogue_fade(game: Any, dt: float) -> None:
    """Smoothly animate dialogue alpha transitions."""
    fade_speed = 1.05
    if game.dialogue.open:
        if game.dialogue.alpha < 255:
            game.dialogue.alpha = min(255, int(game.dialogue.alpha + fade_speed * 255 * dt))
    else:
        pass  # Alpha reset handled by dialogue.close()


def update_tooltip(game: Any, dt: float, object_tooltips: dict[str, str]) -> None:
    """Update tooltip target and alpha based on hovered objects."""
    tooltip_fade_speed = 1.5
    mouse_pos = pygame.mouse.get_pos()

    hovered = None
    for obj in game.objects:
        if obj["rect"].collidepoint(mouse_pos) and not game.dialogue.open:
            hovered = obj["id"]
            break

    if hovered != game.tooltip_object_id:
        game.tooltip_object_id = hovered
        game.tooltip_alpha = 0

    if game.tooltip_object_id and object_tooltips.get(game.tooltip_object_id):
        if game.tooltip_alpha < 220:
            game.tooltip_alpha = min(220, int(game.tooltip_alpha + tooltip_fade_speed * 220 * dt))
    else:
        if game.tooltip_alpha > 0:
            game.tooltip_alpha = max(0, int(game.tooltip_alpha - tooltip_fade_speed * 220 * dt))


def hovered_object(game: Any) -> dict[str, Any] | None:
    """Return the closest interactive object or world item."""
    body = game.fede.body
    px, py = body.center
    candidates: list[tuple[float, dict[str, Any]]] = []

    for obj in game.objects:
        rx, ry = obj["rect"].center
        dist = ((px - rx) ** 2 + (py - ry) ** 2) ** 0.5
        if dist <= 120:
            candidates.append((dist, obj))

    for item in game.world_items:
        if item.in_inventory or not item.world_pos:
            continue
        rx, ry = item.world_pos.center
        dist = ((px - rx) ** 2 + (py - ry) ** 2) ** 0.5
        if dist <= 100:
            candidates.append((dist, {"id": "world_item", "item": item, "rect": item.world_pos}))

    if not candidates:
        return None

    candidates.sort(key=lambda x: x[0])
    return candidates[0][1]


def open_context_menu(game: Any, candidates: list["NearbyCandidate"]) -> None:
    """Open a context menu with nearby interactions."""
    game.dialogue.close()

    lines = ["Interazioni vicine:"]
    choices: list[Choice] = []

    action_labels = {
        "tavolo": "Pulisci/Raccogli",
        "frigo": "Apri frigo",
        "dispensa": "Apri dispensa",
        "piano_cottura": "Cucina",
        "letto": "Dormi",
        "divano": "Siediti",
        "finestra": "Guarda fuori",
        "porta": "Vai alla porta",
        "tv": "Accendi TV",
        "gabinetto": "Usa gabinetto",
        "doccia": "Fai la doccia",
    }

    for candidate in candidates:
        if candidate.get("type") == "item":
            item = cast("NearbyItemCandidate", candidate)["item"]
            item_idx = game.world_items.index(item) if item in game.world_items else -1
            choices.append(Choice(f"📦 Prendi: {item.name}", "CONTEXT_ITEM_TAKE", item_idx))
        else:
            obj_id = cast("NearbyObjectCandidate | NearbyNPCCandidate", candidate)["id"]
            action = action_labels.get(obj_id, "Interagisci")
            choices.append(Choice(action, "CONTEXT_INTERACT", obj_id))

    choices.append(Choice("Annulla", "CLOSE"))
    game.say("Interazione", lines, choices)
