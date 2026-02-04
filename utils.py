"""Utility functions condivise tra i vari moduli del gioco"""

import random
from typing import Any


def hour_of(minutes: float) -> int:
    """Calcola l'ora da minuti di gioco (0-23)"""
    return int(minutes // 60) % 24


def is_night(minutes: float) -> bool:
    """Controlla se è notte (22:00 - 06:00)"""
    hour = hour_of(minutes)
    return hour >= 22 or hour < 6


def weighted_choice(items: list[tuple[float, Any]]) -> Any:
    """Scelta casuale pesata da lista di tuple (peso, valore)"""
    total = sum(w for w, _ in items)
    if total <= 0:
        return items[0][1] if items else None
    r = random.uniform(0, total)
    acc = 0.0
    for w, val in items:
        acc += w
        if r <= acc:
            return val
    return items[-1][1] if items else None
