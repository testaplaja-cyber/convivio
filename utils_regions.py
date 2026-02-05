"""Character utility functions for region assignment and dialogue variation."""

import random
from typing import TYPE_CHECKING

from data_regions import (
    DIALOGUE_VARIANTS_BY_REGION,
    ITALIAN_REGIONS,
    REGION_FREQUENCY_MILANO,
    REGION_PROFILES,
)

if TYPE_CHECKING:
    from models.meta import Character


def get_random_region(distribution: dict[str, float] | None = None) -> str:
    """Get random Italian region for a character.

    Args:
        distribution: Dict of region -> frequency. If None, uses uniform distribution.

    Returns:
        Random Italian region name
    """
    if distribution is None:
        return random.choice(ITALIAN_REGIONS)

    # Weighted choice based on distribution
    regions = list(distribution.keys())
    weights = list(distribution.values())
    return random.choices(regions, weights=weights, k=1)[0]


def get_region_profile(region: str) -> dict:
    """Get personality profile for a region.

    Args:
        region: Region name

    Returns:
        Dict with dialect, traits, capital
    """
    return REGION_PROFILES.get(
        region,
        {
            "dialect": "italiano",
            "traits": ["neutrale"],
            "capital": "Unknown",
        },
    )


def get_region_traits(region: str) -> list[str]:
    """Get personality traits for a region.

    Args:
        region: Region name

    Returns:
        List of personality trait strings
    """
    profile = get_region_profile(region)
    traits: list[str] = profile.get("traits", ["neutrale"])
    return traits


def get_dialect(region: str) -> str:
    """Get dialect name for a region.

    Args:
        region: Region name

    Returns:
        Dialect name
    """
    profile = get_region_profile(region)
    dialect: str = profile.get("dialect", "italiano")
    return dialect


def get_dialogue_variant(region: str, context: str = "greeting") -> str:
    """Get dialogue variant based on character region.

    Args:
        region: Character region
        context: "greeting", "farewell", or "style"

    Returns:
        Dialogue string or style description
    """
    variant = DIALOGUE_VARIANTS_BY_REGION.get(region, {})
    return variant.get(context, "")


def assign_region_to_character(character: "Character") -> None:
    """Assign Italian region to a character (mutates character).

    Args:
        character: Character object to assign region to
    """
    # Use Milano distribution by default (characters likely live in Milano)
    character.region = get_random_region(REGION_FREQUENCY_MILANO)


# Example usage for NPC creation:
#
# from data_regions import get_random_region
# from models import Character
#
# npc = Character(
#     name="Marco",
#     region=get_random_region(REGION_FREQUENCY_MILANO),
#     job="Avvocato"
# )
