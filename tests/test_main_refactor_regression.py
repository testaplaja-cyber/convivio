from __future__ import annotations

from types import SimpleNamespace
from typing import cast

import pygame

from main import Game
from main_types import (
    NearbyItemCandidate,
    NearbyNPCCandidate,
    NearbyObjectCandidate,
    parse_int_payload,
)


class _NearbyProbe:
    def __init__(self) -> None:
        self.fede = SimpleNamespace(body=pygame.Rect(100, 100, 20, 20))
        self.npc_system = SimpleNamespace(
            npc_states=[
                SimpleNamespace(x=120.0, y=110.0, character=SimpleNamespace(name="Ada")),
            ]
        )
        self.objects = [
            {"id": "door", "rect": pygame.Rect(180, 100, 20, 20), "solid": True},
        ]
        self.world_items = [
            SimpleNamespace(in_inventory=False, world_pos=pygame.Rect(250, 100, 10, 10)),
        ]


def test_parse_int_payload_valid_and_invalid_inputs() -> None:
    assert parse_int_payload(7) == 7
    assert parse_int_payload("42") == 42
    assert parse_int_payload(" 003 ") == 3
    assert parse_int_payload(None) is None
    assert parse_int_payload("not-a-number") is None


def test_nearby_candidates_keeps_npc_object_item_behavior() -> None:
    probe = _NearbyProbe()

    result = Game._nearby_candidates(cast(Game, probe), max_dist=500)

    assert [entry["type"] for entry in result] == ["npc", "object", "item"]
    npc_entry = cast(NearbyNPCCandidate, result[0])
    object_entry = cast(NearbyObjectCandidate, result[1])
    item_entry = cast(NearbyItemCandidate, result[2])

    assert npc_entry["id"] == "npc:Ada"
    assert object_entry["id"] == "door"
    assert item_entry["item"] is probe.world_items[0]
