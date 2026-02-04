"""Trait Effects System - Activates trait.effects modifiers in gameplay.

This module provides helper functions to read effects from TRAITS_MAP
and apply them to gameplay calculations.

Created: 2026-02-03 (Social Ecosystem activation - Priority High)
"""

from typing import Any

from models.archetypes import TRAITS_MAP


def get_trait_effects(traits: list[str], effect_key: str) -> float:
    """Calculate aggregated effect modifier from a list of traits.

    Args:
        traits: List of trait names (e.g., ["Disordinato", "Gourmet"])
        effect_key: Effect to calculate (e.g., "dirt_generation", "cooking_quality_bonus")

    Returns:
        Multiplicative effect value (default 1.0 if no traits have this effect)

    Example:
        >>> get_trait_effects(["Disordinato"], "dirt_generation")
        1.6  # Disordinato has dirt_generation: 1.6
        >>> get_trait_effects(["Gourmet"], "cooking_quality_bonus")
        1.5  # Gourmet has cooking_quality_bonus: 1.5
        >>> get_trait_effects(["Loner"], "dirt_generation")
        1.0  # Loner has no dirt_generation effect
    """
    total_modifier = 1.0

    for trait_name in traits:
        trait_data = TRAITS_MAP.get(trait_name)
        if not trait_data:
            continue

        effects: dict[str, Any] = trait_data.get("effects", {})
        effect_value = effects.get(effect_key)

        if effect_value is not None:
            # Multiplicative stacking
            total_modifier *= effect_value

    return total_modifier


def get_needs_decay_mult(traits: list[str], need_name: str) -> float:
    """Calculate needs decay multiplier from traits.

    Args:
        traits: List of trait names
        need_name: Need type ("fame", "sonno", "igiene", "bagno")

    Returns:
        Needs decay multiplier (default 1.0)

    Example:
        >>> get_needs_decay_mult(["Metabolismo Rapido"], "fame")
        1.4  # Metabolismo Rapido has needs_decay_mult: {"fame": 1.4}
    """
    total_mult = 1.0

    for trait_name in traits:
        trait_data = TRAITS_MAP.get(trait_name)
        if not trait_data:
            continue

        needs_mult: dict[str, float] = trait_data.get("needs_decay_mult", {})
        mult_value = needs_mult.get(need_name)

        if mult_value is not None:
            total_mult *= mult_value

    return total_mult


def get_frustration_mult(traits: list[str]) -> float:
    """Calculate frustration multiplier from traits.

    Args:
        traits: List of trait names

    Returns:
        Frustration multiplier (default 1.0)

    Example:
        >>> get_frustration_mult(["Meticoloso"])
        1.5  # Meticoloso has frustration_mult: 1.5
    """
    total_mult = 1.0

    for trait_name in traits:
        trait_data = TRAITS_MAP.get(trait_name)
        if not trait_data:
            continue

        fru_mult = trait_data.get("frustration_mult", 1.0)
        total_mult *= fru_mult

    return total_mult


def get_action_duration_mult(traits: list[str]) -> float:
    """Calculate action duration multiplier from traits.

    Args:
        traits: List of trait names

    Returns:
        Action duration multiplier (default 1.0)

    Example:
        >>> get_action_duration_mult(["Atletico"])
        0.85  # Atletico has action_duration_mult: 0.85
    """
    total_mult = 1.0

    for trait_name in traits:
        trait_data = TRAITS_MAP.get(trait_name)
        if not trait_data:
            continue

        duration_mult = trait_data.get("action_duration_mult", 1.0)
        total_mult *= duration_mult

    return total_mult


# Quick reference for available effects
AVAILABLE_EFFECTS = {
    "noise_generation",  # Rumoroso: 2.0, Insonne: 1.3
    "dirt_generation",  # Disordinato: 1.6
    "cleaning_efficiency",  # Meticoloso: 1.4
    "cleaning_priority",  # Meticoloso: 1.8, Disordinato: 0.3, Germofobico: 1.5
    "cooking_quality_bonus",  # Gourmet: 1.5
    "low_quality_penalty",  # Gourmet: 2.0
    "bathroom_duration_mult",  # Occupatore Seriale: 2.0
    "dirt_tolerance",  # Germofobico: 0.3
    "affinity_volatility",  # Emotiva: 1.8
    "hidden_sabotage",  # Passivo-Aggressiva: 1.5
    "communication_penalty",  # Passivo-Aggressiva: 0.5
    "social_battery",  # Loner: 0.4
    "conversation_preference",  # Socievole: 1.6
    "mediation_skill",  # Pacifista: 1.5
    "risk_aversion",  # Responsabile: 0.6
    "health_anxiety",  # Ipocondriaca: 1.8
    "disease_resistance",  # Salutista: 1.3
    "resource_waste",  # Minimalist: 0.5
    "rule_breaking",  # Ribelle: 1.6
    "autonomy_need",  # Indipendente: 1.5
    "creative_impulse",  # Creativa: 1.4
    "bonding_speed",  # Affettuosa: 1.5
    "resource_extraction",  # Parassita: 1.7
    "manipulation_skill",  # Manipolatore: 1.6
    "toxicity_spread",  # Tossica: 1.5
    "faction_switching",  # Opportunista: 1.8
    "advantage_seeking",  # Opportunista: 1.6
    "incompatibility_mult",  # Intollerante: 1.7
    "conflict_threshold",  # Intollerante: 0.6
    "risk_taking",  # Avventuriero: 1.6
    "exploration_bonus",  # Avventuriero: 1.5
    "screen_time",  # Dipendente Tech: 1.8
    "social_media_mult",  # Dipendente Tech: 1.6
    "stamina",  # Atletico: 1.4
    "physical_activity",  # Atletico: 1.5
    "morale_boost",  # Ottimista: 1.5
    "frustration_recovery",  # Ottimista: 1.3
    "morale_penalty",  # Pessimista: 0.7
    "anxiety",  # Pessimista: 1.4
    "task_avoidance",  # Pigro: 1.6
    "rest_preference",  # Pigro: 1.5
    "goal_focus",  # Ambiziosa: 1.6
    "economic_drive",  # Ambiziosa: 1.5
}
