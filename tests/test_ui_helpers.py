from types import SimpleNamespace

import pygame

from ui.ui_helpers import hovered_object, open_context_menu


def make_game():
    g = SimpleNamespace()
    # fede body centered near (55,55)
    g.fede = SimpleNamespace(body=pygame.Rect(50, 50, 10, 10))
    # world items and objects lists
    g.objects = []
    g.world_items = []
    # Minimal dialogue and say implementations used by open_context_menu
    g.dialogue = SimpleNamespace(close=lambda: None)
    g.last_say = None

    def say(title, lines, choices):
        g.last_say = (title, lines, choices)

    g.say = say
    return g


def test_hovered_object_none_when_empty():
    g = make_game()
    assert hovered_object(g) is None


def test_hovered_object_prefers_closest_world_item():
    g = make_game()
    # place an object far away
    g.objects = [{"id": "frigo", "rect": pygame.Rect(150, 50, 10, 10)}]
    # world item close to fede
    world_item = SimpleNamespace(
        in_inventory=False, world_pos=pygame.Rect(60, 50, 6, 6), name="Chiave"
    )
    g.world_items = [world_item]

    res = hovered_object(g)
    assert res is not None
    assert res.get("id") == "world_item"


def test_open_context_menu_appends_and_calls_say():
    g = make_game()
    # Candidate: an item and an object
    item = SimpleNamespace(
        in_inventory=False, world_pos=pygame.Rect(60, 50, 6, 6), name="Portafoglio"
    )
    candidates = [
        {"type": "item", "item": item, "rect": item.world_pos},
        {"type": "object", "id": "frigo", "rect": pygame.Rect(150, 50, 10, 10)},
    ]

    open_context_menu(g, candidates)

    assert g.last_say is not None
    title, lines, choices = g.last_say
    assert title == "Interazione"
    labels = [c.label for c in choices]
    assert any("Prendi" in lbl for lbl in labels) or any("Interagisci" in lbl for lbl in labels)
