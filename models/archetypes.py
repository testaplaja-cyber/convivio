"""
Sistema di Archetipi e Traits per CONVIVIO.

Definisce:
- 32 Traits (fisici + comportamentali)
- 20 Archetipi emergenti da Traits + MILANO
- Funzione compute_archetype() per calcolo automatico
"""

from typing import Any, cast

# ============================================================================
# TRAITS DEFINITION (32 totali)
# ============================================================================

TRAITS_MAP: dict[str, dict[str, Any]] = {
    # --- FISICHE (3) ---
    "Vescica Debole": {
        "category": "fisica",
        "frustration_mult": 1.3,
        "needs_decay_mult": {"bagno": 1.5},
        "action_duration_mult": 1.0,
        "effects": {},
    },
    "Metabolismo Rapido": {
        "category": "fisica",
        "frustration_mult": 1.2,
        "needs_decay_mult": {"fame": 1.4},
        "action_duration_mult": 0.9,
        "effects": {},
    },
    "Insonne": {
        "category": "fisica",
        "frustration_mult": 1.4,
        "needs_decay_mult": {"sonno": 0.7},
        "action_duration_mult": 1.1,
        "effects": {"noise_generation": 1.3},
    },
    # --- COMPORTAMENTALI (29) ---
    "Meticoloso": {
        "category": "comportamentale",
        "frustration_mult": 1.5,
        "needs_decay_mult": {},
        "action_duration_mult": 1.2,
        "effects": {"cleaning_priority": 1.8, "cleaning_efficiency": 1.4},
    },
    "Disordinato": {
        "category": "comportamentale",
        "frustration_mult": 0.8,
        "needs_decay_mult": {},
        "action_duration_mult": 0.8,
        "effects": {"dirt_generation": 1.6, "cleaning_priority": 0.3},
    },
    "Rumoroso": {
        "category": "comportamentale",
        "frustration_mult": 0.9,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"noise_generation": 2.0},
    },
    "Gourmet": {
        "category": "comportamentale",
        "frustration_mult": 1.4,
        "needs_decay_mult": {},
        "action_duration_mult": 1.3,
        "effects": {"cooking_quality_bonus": 1.5, "low_quality_penalty": 2.0},
    },
    "Occupatore Seriale": {
        "category": "comportamentale",
        "frustration_mult": 1.1,
        "needs_decay_mult": {},
        "action_duration_mult": 1.5,
        "effects": {"bathroom_duration_mult": 2.0},
    },
    "Germofobico": {
        "category": "comportamentale",
        "frustration_mult": 1.6,
        "needs_decay_mult": {"igiene": 1.5},
        "action_duration_mult": 1.2,
        "effects": {"dirt_tolerance": 0.3, "cleaning_priority": 1.5},
    },
    "Emotiva": {
        "category": "comportamentale",
        "frustration_mult": 1.3,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"affinity_volatility": 1.8},
    },
    "Passivo-Aggressiva": {
        "category": "comportamentale",
        "frustration_mult": 1.2,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"hidden_sabotage": 1.5, "communication_penalty": 0.5},
    },
    "Pacifista": {
        "category": "comportamentale",
        "frustration_mult": 0.9,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"conflict_avoidance": 2.0, "mediation_bonus": 1.5},
    },
    "Loner": {
        "category": "comportamentale",
        "frustration_mult": 1.3,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"social_battery_decay": 2.0, "privacy_need": 1.8},
    },
    "Socievole": {
        "category": "comportamentale",
        "frustration_mult": 1.2,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"social_battery_decay": 0.5, "interaction_seeking": 1.8},
    },
    "Responsabile": {
        "category": "comportamentale",
        "frustration_mult": 1.1,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"task_completion_bonus": 1.3, "resource_management": 1.4},
    },
    "Ipocondriaca": {
        "category": "comportamentale",
        "frustration_mult": 1.5,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"health_anxiety": 2.0, "medicine_usage": 1.6},
    },
    "Salutista": {
        "category": "comportamentale",
        "frustration_mult": 1.1,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"disease_resistance": 1.3, "healthy_food_preference": 1.5},
    },
    "Minimalist": {
        "category": "comportamentale",
        "frustration_mult": 0.8,
        "needs_decay_mult": {},
        "action_duration_mult": 0.9,
        "effects": {"resource_consumption": 0.7, "clutter_tolerance": 0.4},
    },
    "Ribelle": {
        "category": "comportamentale",
        "frustration_mult": 1.2,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"authority_resistance": 1.8, "rule_breaking": 1.5},
    },
    "Indipendente": {
        "category": "comportamentale",
        "frustration_mult": 1.1,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"cooperation_penalty": 0.6, "self_reliance": 1.5},
    },
    "Creativa": {
        "category": "comportamentale",
        "frustration_mult": 1.0,
        "needs_decay_mult": {},
        "action_duration_mult": 1.1,
        "effects": {"problem_solving": 1.4, "unconventional_solutions": 1.6},
    },
    "Affettuosa": {
        "category": "comportamentale",
        "frustration_mult": 1.1,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"affinity_gain_mult": 1.4, "emotional_support": 1.5},
    },
    "Parassita": {
        "category": "comportamentale",
        "frustration_mult": 0.7,
        "needs_decay_mult": {},
        "action_duration_mult": 0.9,
        "effects": {"resource_theft": 1.3, "contribution_penalty": 0.3},
    },
    "Tossica": {
        "category": "comportamentale",
        "frustration_mult": 1.0,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"affinity_decay_mult": 1.6, "conflict_generation": 1.8},
    },
    "Sensibile al Rumore": {
        "category": "comportamentale",
        "frustration_mult": 1.5,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"noise_tolerance": 0.3, "sleep_disruption": 1.7},
    },
    "Manipolatore": {
        "category": "comportamentale",
        "frustration_mult": 1.0,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"influence_bonus": 1.5, "trust_penalty": 0.6},
    },
    "Opportunista": {
        "category": "comportamentale",
        "frustration_mult": 0.9,
        "needs_decay_mult": {},
        "action_duration_mult": 0.95,
        "effects": {"faction_switching": 1.8, "advantage_seeking": 1.6},
    },
    # --- NUOVI (6 per 20 archetipi) ---
    "Intollerante": {
        "category": "comportamentale",
        "frustration_mult": 1.4,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"incompatibility_mult": 1.7, "conflict_threshold": 0.6},
    },
    "Avventuriero": {
        "category": "comportamentale",
        "frustration_mult": 1.0,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"risk_taking": 1.6, "exploration_bonus": 1.5},
    },
    "Dipendente Tech": {
        "category": "comportamentale",
        "frustration_mult": 1.2,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"screen_time": 1.8, "social_media_mult": 1.6},
    },
    "Atletico": {
        "category": "comportamentale",
        "frustration_mult": 0.9,
        "needs_decay_mult": {},
        "action_duration_mult": 0.85,
        "effects": {"stamina": 1.4, "physical_activity": 1.5},
    },
    "Ottimista": {
        "category": "comportamentale",
        "frustration_mult": 0.8,
        "needs_decay_mult": {},
        "action_duration_mult": 1.0,
        "effects": {"morale_boost": 1.5, "frustration_recovery": 1.3},
    },
    "Pessimista": {
        "category": "comportamentale",
        "frustration_mult": 1.3,
        "needs_decay_mult": {},
        "action_duration_mult": 1.1,
        "effects": {"morale_penalty": 0.7, "anxiety": 1.4},
    },
    "Pigro": {
        "category": "comportamentale",
        "frustration_mult": 0.9,
        "needs_decay_mult": {},
        "action_duration_mult": 1.4,
        "effects": {"task_avoidance": 1.6, "rest_preference": 1.5},
    },
    "Ambiziosa": {
        "category": "comportamentale",
        "frustration_mult": 1.2,
        "needs_decay_mult": {},
        "action_duration_mult": 0.9,
        "effects": {"goal_focus": 1.6, "economic_drive": 1.5},
    },
}

# Export a compatibility `TRAITS` name expected by older code/tests as a
# simple list of trait names while preserving the full mapping under
# `TRAITS_MAP` for internal or lookup uses.


# Compatibility wrapper: expose `TRAITS` as an object that behaves both
# like a sequence (list of trait names) and like a mapping (trait -> data).
class TraitsCompat(list):
    """List-like view of trait names with mapping accessors for legacy code.

    - Iteration and `isinstance(..., list)` behave like a list of trait names.
    - `.items()`, `.keys()`, `.values()` and key-based lookups delegate to
      the underlying mapping (`TRAITS_MAP`).
    """

    def __init__(self, mapping: dict[str, dict[str, Any]]):
        super().__init__(list(mapping.keys()))
        self._map = mapping

    # Mapping-like interfaces
    def items(self) -> Any:
        return self._map.items()

    def keys(self) -> Any:
        return self._map.keys()

    def values(self) -> Any:
        return self._map.values()

    def get(self, key: int | str, default: Any = None) -> Any:
        # Support both integer indexing and key lookup
        if isinstance(key, int):
            return list.__getitem__(self, key)
        return self._map.get(key, default)

    def __getitem__(self, key: object) -> Any:
        # Support both integer indexing and key lookup
        if isinstance(key, int):
            return list.__getitem__(self, key)
        if isinstance(key, slice):
            return list.__getitem__(self, key)
        if isinstance(key, str):
            return self._map[key]
        raise TypeError("Invalid key type for TraitsCompat.__getitem__")


# Public `TRAITS` object: sequence + mapping compatibility
TRAITS = TraitsCompat(TRAITS_MAP)

# ============================================================================
# ARCHETYPES DEFINITION (20 totali)
# ============================================================================

ARCHETYPES: dict[str, dict[str, Any]] = {
    "L'Ombra": {
        "keys": ["Loner", "Indipendente"],
        "milano": {"I": "<4", "O": ">6"},
        "sum_threshold": 10,
        "effects": {
            "social_battery_decay": 2.0,
            "privacy_need": 2.0,
            "cooperation_penalty": 0.5,
        },
        "compat": ["Loner", "Indipendente", "Sensibile al Rumore"],
        "incompat": ["Socievole", "Rumoroso", "Affettuosa"],
    },
    "Il Motore": {
        "keys": ["Meticoloso", "Responsabile"],
        "milano": {"M": ">=7", "L": ">=5"},
        "sum_threshold": 12,
        "effects": {
            "cleaning_priority": 2.0,
            "action_duration_mult": 0.7,
            "task_completion_bonus": 1.5,
        },
        "compat": ["Meticoloso", "Responsabile", "Minimalist"],
        "incompat": ["Disordinato", "Pigro", "Parassita"],
    },
    "L'Edonista": {
        "keys": ["Gourmet", "Pigro"],
        "milano": {"A": ">=6", "O": ">5"},
        "sum_threshold": 11,
        "effects": {
            "cooking_quality_bonus": 1.8,
            "comfort_seeking": 1.6,
            "task_avoidance": 1.4,
        },
        "compat": ["Gourmet", "Pigro", "Socievole"],
        "incompat": ["Salutista", "Meticoloso", "Responsabile"],
    },
    "Il Parassita": {
        "keys": ["Parassita", "Opportunista", "Manipolatore"],
        "milano": {"O": ">=8", "A": ">4"},
        "sum_threshold": 12,
        "effects": {
            "resource_theft": 1.25,
            "contribution_penalty": 0.25,
            "furti_prob": 0.10,
        },
        "compat": ["Opportunista", "Manipolatore"],
        "incompat": ["Responsabile", "Pacifista", "Affettuosa"],
    },
    "Il Mediatore": {
        "keys": ["Pacifista"],
        "milano": {"L": ">=7", "I": ">=6"},
        "sum_threshold": 13,
        "effects": {
            "conflict_resolution": 2.0,
            "mediation_bonus": 1.8,
            "affinity_stabilization": 1.4,
        },
        "compat": ["Pacifista", "Emotiva", "Affettuosa"],
        "incompat": ["Ribelle", "Passivo-Aggressiva", "Tossica"],
    },
    "Il Territoriale": {
        "keys": ["Ribelle", "Rumoroso"],
        "milano": {"N": ">=6", "O": ">5"},
        "sum_threshold": 11,
        "effects": {
            "space_claiming": 1.8,
            "noise_generation": 1.6,
            "authority_resistance": 1.5,
        },
        "compat": ["Ribelle", "Rumoroso", "Indipendente"],
        "incompat": ["Pacifista", "Meticoloso", "Sensibile al Rumore"],
    },
    "Il Catalizzatore": {
        "keys": ["Ottimista", "Salutista"],
        "milano": {"I": ">=8", "N": ">=6"},
        "sum_threshold": 14,
        "effects": {
            "morale_boost_aura": 1.5,
            "frustration_reduction": 1.4,
            "health_influence": 1.3,
        },
        "compat": ["Ottimista", "Salutista", "Socievole"],
        "incompat": ["Pessimista", "Tossica", "Loner"],
    },
    "Il Vampiro Sociale": {
        "keys": ["Socievole", "Affettuosa"],
        "milano": {"O": ">=5", "L": ">4"},
        "sum_threshold": 9,
        "effects": {
            "interaction_seeking": 2.0,
            "attention_need": 1.8,
            "social_battery_drain_others": 1.3,
        },
        "compat": ["Socievole", "Affettuosa", "Emotiva"],
        "incompat": ["Loner", "Indipendente", "Sensibile al Rumore"],
    },
    "Il Sognatore": {
        "keys": ["Creativa", "Avventuriero"],
        "milano": {"A": ">=8", "I": ">5"},
        "sum_threshold": 13,
        "effects": {
            "unconventional_solutions": 1.7,
            "risk_taking": 1.5,
            "routine_penalty": 0.7,
        },
        "compat": ["Creativa", "Avventuriero", "Ottimista"],
        "incompat": ["Meticoloso", "Minimalist", "Pessimista"],
    },
    "Il Pragmatico": {
        "keys": ["Minimalist", "Responsabile"],
        "milano": {"M": ">=6", "L": ">=5"},
        "sum_threshold": 11,
        "effects": {
            "resource_efficiency": 1.5,
            "planning_bonus": 1.4,
            "waste_reduction": 1.6,
        },
        "compat": ["Minimalist", "Responsabile", "Salutista"],
        "incompat": ["Disordinato", "Parassita", "Gourmet"],
    },
    "Il Monaco": {
        "keys": ["Pacifista", "Germofobico"],
        "milano": {"N": ">=8", "I": ">=7"},
        "sum_threshold": 15,
        "effects": {
            "cleanliness_obsession": 2.0,
            "isolation_preference": 1.6,
            "purity_seeking": 1.5,
        },
        "compat": ["Pacifista", "Germofobico", "Minimalist"],
        "incompat": ["Disordinato", "Rumoroso", "Socievole"],
    },
    "Il Tecnofilo": {
        "keys": ["Dipendente Tech", "Socievole"],
        "milano": {"O": ">=7", "M": ">5"},
        "sum_threshold": 12,
        "effects": {
            "screen_time": 2.0,
            "online_interaction": 1.7,
            "tech_dependency": 1.5,
        },
        "compat": ["Dipendente Tech", "Socievole", "Creativa"],
        "incompat": ["Minimalist", "Atletico", "Loner"],
    },
    "La Leader": {
        "keys": ["Responsabile"],
        "milano": {"L": ">=9", "A": ">=7"},
        "sum_threshold": 16,
        "effects": {
            "command_authority": 2.0,
            "faction_formation": 1.8,
            "influence_radius": 1.6,
        },
        "compat": ["Responsabile", "Ambiziosa", "Pacifista"],
        "incompat": ["Ribelle", "Parassita", "Indipendente"],
    },
    "Il Sabotatore": {
        "keys": ["Passivo-Aggressiva", "Ribelle"],
        "milano": {"O": ">=6", "A": ">6"},
        "sum_threshold": 12,
        "effects": {
            "hidden_sabotage": 2.0,
            "communication_disruption": 1.6,
            "trust_erosion": 1.5,
        },
        "compat": ["Passivo-Aggressiva", "Ribelle", "Manipolatore"],
        "incompat": ["Pacifista", "Responsabile", "Affettuosa"],
    },
    "L'Artista": {
        "keys": ["Creativa", "Emotiva"],
        "milano": {"I": ">=8", "A": ">=5"},
        "sum_threshold": 13,
        "effects": {
            "creativity_boost": 1.8,
            "emotional_expression": 1.6,
            "sensitivity": 1.5,
        },
        "compat": ["Creativa", "Emotiva", "Socievole"],
        "incompat": ["Minimalist", "Pragmatico", "Pessimista"],
    },
    "Il Guaritore": {
        "keys": ["Salutista", "Ipocondriaca"],
        "milano": {"N": ">=8", "I": ">=7"},
        "sum_threshold": 15,
        "effects": {
            "health_expertise": 1.8,
            "medicine_efficiency": 1.6,
            "care_giving": 1.5,
        },
        "compat": ["Salutista", "Ipocondriaca", "Responsabile"],
        "incompat": ["Parassita", "Pigro", "Ribelle"],
    },
    "Il Ladro": {
        "keys": ["Parassita", "Pigro"],
        "milano": {"O": ">=9", "M": "<3"},
        "sum_threshold": 9,
        "effects": {
            "resource_theft": 1.5,
            "stealth": 1.4,
            "guilt_immunity": 1.6,
        },
        "compat": ["Parassita", "Pigro", "Opportunista"],
        "incompat": ["Responsabile", "Meticoloso", "Pacifista"],
    },
    "Il Profeta": {
        "keys": ["Ottimista", "Avventuriero"],
        "milano": {"I": ">=9", "L": ">=6"},
        "sum_threshold": 15,
        "effects": {
            "vision_sharing": 1.8,
            "inspiration": 1.6,
            "risk_leadership": 1.5,
        },
        "compat": ["Ottimista", "Avventuriero", "Creativa"],
        "incompat": ["Pessimista", "Loner", "Minimalist"],
    },
    "Il Recluso": {
        "keys": ["Loner", "Insonne"],
        "milano": {"I": "<3", "N": ">=7"},
        "sum_threshold": 7,
        "effects": {
            "extreme_isolation": 2.0,
            "nocturnal_activity": 1.8,
            "social_phobia": 1.6,
        },
        "compat": ["Loner", "Insonne", "Sensibile al Rumore"],
        "incompat": ["Socievole", "Affettuosa", "Dipendente Tech"],
    },
    "L'Imprenditore": {
        "keys": ["Avventuriero", "Manipolatore"],
        "milano": {"A": ">=9", "O": ">=8"},
        "sum_threshold": 17,
        "effects": {
            "economic_mastery": 1.8,
            "influence_network": 1.7,
            "risk_calculation": 1.6,
        },
        "compat": ["Avventuriero", "Manipolatore", "Ambiziosa"],
        "incompat": ["Minimalist", "Pacifista", "Pigro"],
    },
}


# ============================================================================
# COMPUTE ARCHETYPE FUNCTION
# ============================================================================


def compute_archetype(traits_list: list[str], milano_dict: dict[str, int]) -> str:
    """
    Computa l'archetipo di un personaggio basato su traits + MILANO stats.

    Score = (len(key_traits_match) * 5) + sum_milano_relevant
    Ritorna l'archetipo con il punteggio più alto.

    Args:
        traits_list: Lista di trait names (es. ["Loner", "Indipendente"])
        milano_dict: Dict con chiavi M, I, L, A, N, O (valori 1-10)

    Returns:
        Nome dell'archetipo (es. "L'Ombra")
    """
    scores: dict[str, float] = {}

    for archetype_name, archetype_data in ARCHETYPES.items():
        score = 0.0

        # 1. Match key traits (peso 5x per ogni match - aumentato per priorità trait)
        key_traits: list[str] = archetype_data["keys"]
        matched_traits = sum(1 for trait in key_traits if trait in traits_list)
        score += matched_traits * 5  # aumentato da 2 a 5

        # 2. Check MILANO conditions
        milano_conditions: dict[str, str] = archetype_data["milano"]
        milano_sum = 0

        for stat_key, condition in milano_conditions.items():
            stat_value = milano_dict.get(stat_key, 5)  # default 5 se manca

            # Parse condition (es. ">=7", "<4", ">6")
            if ">=" in condition:
                threshold = int(condition.replace(">=", ""))
                if stat_value >= threshold:
                    milano_sum += stat_value
            elif "<=" in condition:
                threshold = int(condition.replace("<=", ""))
                if stat_value <= threshold:
                    milano_sum += stat_value
            elif ">" in condition:
                threshold = int(condition.replace(">", ""))
                if stat_value > threshold:
                    milano_sum += stat_value
            elif "<" in condition:
                threshold = int(condition.replace("<", ""))
                if stat_value < threshold:
                    milano_sum += stat_value
            elif "==" in condition:
                threshold = int(condition.replace("==", ""))
                if stat_value == threshold:
                    milano_sum += stat_value

        # 3. Check sum_threshold (only if at least 1 key trait matched)
        sum_threshold = archetype_data["sum_threshold"]
        if matched_traits > 0 and milano_sum >= sum_threshold:
            score += milano_sum

        scores[archetype_name] = score

    # Ritorna archetipo con score massimo
    if not scores:
        return "Nessuno"  # fallback

    max_archetype = max(scores, key=scores.get)  # type: ignore
    max_score = scores[max_archetype]

    # Se nessun match (score 0), ritorna "Nessuno"
    if max_score == 0:
        return "Nessuno"

    return max_archetype


# ============================================================================
# VALIDATION FUNCTION (per testing)
# ============================================================================


def validate_archetype_computation() -> None:
    """
    Valida il compute_archetype() con i 10 protagonisti hardcoded.
    """
    # NOTE: I protagonisti usano trait names corretti dal dict TRAITS
    PROTAGONISTS_TEST = [
        {
            "name": "Gigi",
            "traits": ["Intollerante", "Indipendente", "Loner"],
            "milano": {"M": 3, "I": 2, "L": 2, "A": 6, "N": 5, "O": 7},
            "expected": "L'Ombra",
        },
        {
            "name": "Sofia",
            "traits": ["Socievole", "Emotiva", "Affettuosa"],
            "milano": {"M": 5, "I": 7, "L": 4, "A": 3, "N": 6, "O": 4},
            "expected": "Il Vampiro Sociale",
        },
        {
            "name": "Federica",
            "traits": ["Meticoloso", "Responsabile", "Minimalist"],
            "milano": {"M": 8, "I": 5, "L": 7, "A": 4, "N": 8, "O": 3},
            "expected": "Il Motore",
        },
        {
            "name": "Andrea",
            "traits": ["Gourmet", "Pigro"],
            "milano": {"M": 4, "I": 6, "L": 3, "A": 6, "N": 4, "O": 8},  # A:6 invece di 5
            "expected": "L'Edonista",
        },
        {
            "name": "Matteo",
            "traits": ["Pacifista"],
            "milano": {"M": 6, "I": 9, "L": 8, "A": 2, "N": 7, "O": 5},
            "expected": "Il Mediatore",
        },
        {
            "name": "Nadia",
            "traits": ["Disordinato", "Ribelle", "Creativa"],
            "milano": {"M": 2, "I": 4, "L": 1, "A": 9, "N": 3, "O": 9},
            "expected": "Il Sognatore",
        },
        {
            "name": "Luca",
            "traits": ["Ribelle", "Rumoroso", "Passivo-Aggressiva"],
            "milano": {"M": 5, "I": 3, "L": 5, "A": 7, "N": 6, "O": 6},
            "expected": "Il Territoriale",
        },
        {
            "name": "Elena",
            "traits": ["Germofobico", "Salutista", "Ipocondriaca"],
            "milano": {"M": 7, "I": 8, "L": 6, "A": 4, "N": 9, "O": 2},
            "expected": "Il Catalizzatore",
        },
        {
            "name": "Marco",
            "traits": ["Parassita", "Opportunista", "Manipolatore"],
            "milano": {"M": 3, "I": 5, "L": 2, "A": 8, "N": 4, "O": 10},
            "expected": "Il Parassita",
        },
        {
            "name": "Viola",
            "traits": ["Responsabile", "Ambiziosa"],
            "milano": {"M": 9, "I": 7, "L": 9, "A": 10, "N": 8, "O": 7},
            "expected": "Il Pragmatico",
        },
    ]

    print("\n=== ARCHETYPE VALIDATION ===\n")
    all_match = True

    for protagonist in PROTAGONISTS_TEST:
        traits = list(cast(list[str], protagonist["traits"]))
        milano = cast(dict[str, int], protagonist["milano"])
        computed = compute_archetype(traits, milano)
        expected = protagonist["expected"]
        match = "✅" if computed == expected else "❌"

        if computed != expected:
            all_match = False

        print(
            f"{match} {protagonist['name']:10} | Expected: {expected:20} | Computed: {computed:20}"
        )

    if all_match:
        print("\n✅ Tutti i protagonisti matchano l'archetipo atteso!")
    else:
        print("\n❌ ATTENZIONE: Alcuni archetipi non matchano. Verifica i threshold.")


# ============================================================================
# TRAIT COMPATIBILITY SYSTEM
# ============================================================================


def calculate_trait_compatibility(
    traits_a: list[str],
    traits_b: list[str],
    archetype_a: str,
    archetype_b: str,
) -> float:
    """
    Calcola bonus/malus di affinità basato su compatibilità tra trait.

    Logica:
    - Per ogni trait in traits_a che appare in archetype_b["compat"]: +2 affinity
    - Per ogni trait in traits_a che appare in archetype_b["incompat"]: -3 affinity
    - Simmetrico: stesso check per traits_b vs archetype_a

    Args:
        traits_a: Lista dei trait del personaggio A
        traits_b: Lista dei trait del personaggio B
        archetype_a: Nome dell'archetipo del personaggio A
        archetype_b: Nome dell'archetipo del personaggio B

    Returns:
        float: Modificatore di affinità iniziale (può essere negativo)
    """
    modifier = 0.0

    # Ottieni definizioni archetipi (fallback a dict vuoto se non esistono)
    arch_data_a = ARCHETYPES.get(archetype_a, {})
    arch_data_b = ARCHETYPES.get(archetype_b, {})

    # Estrai liste compat/incompat (default a lista vuota)
    compat_a = set(arch_data_a.get("compat", []))
    incompat_a = set(arch_data_a.get("incompat", []))
    compat_b = set(arch_data_b.get("compat", []))
    incompat_b = set(arch_data_b.get("incompat", []))

    # Check: quanti trait di B sono compatibili/incompatibili con archetipo di A
    for trait in traits_b:
        if trait in compat_a:
            modifier += 2.0
        if trait in incompat_a:
            modifier -= 3.0

    # Check simmetrico: quanti trait di A sono compatibili/incompatibili con archetipo di B
    for trait in traits_a:
        if trait in compat_b:
            modifier += 2.0
        if trait in incompat_b:
            modifier -= 3.0

    return modifier


# ============================================================================
# MAIN (per testing standalone)
# ============================================================================

if __name__ == "__main__":
    validate_archetype_computation()
