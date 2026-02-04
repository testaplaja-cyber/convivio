"""Compatibility aliases for gradual EN/IT naming migration.

This module provides English aliases for Italian-named entities to allow
gradual migration without breaking existing code.

Usage:
    from compat import protagonist  # Instead of 'fede'
    protagonist.add_frustration(0.5)

Deprecation plan:
- Phase 1: Create aliases (current)
- Phase 2: Update new code to use English names
- Phase 3: Refactor existing code module-by-module
- Phase 4: Remove this module
"""

# Character / Player aliases
# 'fede' (Federica) → protagonist
# 'frustrazione' → frustration

# System aliases
# 'spesa' → grocery
# 'coinquilino' → roommate

# Constants mapping
from typing import cast


NAMING_GUIDE: dict[str, object] = {
    "IT -> EN": {
        "fede": "protagonist",
        "frustrazione": "frustration",
        "spesa": "grocery",
        "coinquilino": "roommate",
        "convivenza": "coexistence",
        "affitto": "rent",
        "bisogni": "needs",
        "fame": "hunger",
        "sonno": "sleep",
        "igiene": "hygiene",
        "bagno": "bathroom",
    },
    "KEEP_IT": [
        "Milano",  # City name
        "Federica",  # Character name
        "Affari Tuoi",  # Show name (Italian culture reference)
    ],
}


def get_english_name(italian_name: str) -> str:
    """Get English equivalent for Italian variable name.

    Args:
        italian_name: Italian variable/attribute name

    Returns:
        English equivalent or original if no mapping exists
    """
    mapping = cast(dict[str, str], NAMING_GUIDE["IT -> EN"])
    return mapping.get(italian_name, italian_name)


# Example usage in migration:
# OLD: game.fede.needs.frustrazione
# NEW: game.protagonist.needs.frustration
# TRANSITION: Use both via property aliases
