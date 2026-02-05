"""Dialogue system: loader and gating for stat/trait/convivenza-based dialogues.

This module provides a minimal runtime used by tests and integration:
- `load_dialogues(path)` -> list[dict]
- `find_matching_dialogues(dialogues, context, milano, traits, convivenza)` -> list[dict]

The implementation is intentionally small and dependency-free so it can be
integrated gradually into the game's `DialogueSystem` class.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import logging
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class RawDialogueCondition:
    min_stat: dict[str, int]
    max_stat: dict[str, int]
    convivenza: str | None
    required_traits: list[str]
    forbidden_traits: list[str]


def _normalize_condition(raw: dict[str, Any]) -> RawDialogueCondition:
    return RawDialogueCondition(
        min_stat=raw.get("min_stat", {}) or {},
        max_stat=raw.get("max_stat", {}) or {},
        convivenza=raw.get("convivenza"),
        required_traits=raw.get("required_traits", []) or [],
        forbidden_traits=raw.get("forbidden_traits", []) or [],
    )


def load_dialogues(path: str) -> list[dict[str, Any]]:
    """Load dialogues JSON produced by tools into Python list.

    Args:
        path: relative path to JSON file

    Returns:
        List of dialogue dicts as stored in the JSON
    """
    with open(path, encoding="utf-8") as f:
        data: list[dict[str, Any]] = json.load(f)
        return data


def _condition_matches(
    cond: RawDialogueCondition, milano: dict[str, int], traits: list[str], convivenza: str | None
) -> bool:
    # Check convivenza if specified
    if cond.convivenza is not None and convivenza is not None:
        if cond.convivenza != convivenza:
            return False

    # Check min stats
    for k, v in cond.min_stat.items():
        try:
            if milano.get(k, 0) < int(v):
                return False
        except Exception as e:
            logger.debug(
                "_condition_matches: min_stat check failed for %s: %s", k, e, exc_info=True
            )
            return False

    # Check max stats
    for k, v in cond.max_stat.items():
        try:
            if milano.get(k, 999) > int(v):
                return False
        except Exception as e:
            logger.debug(
                "_condition_matches: max_stat check failed for %s: %s", k, e, exc_info=True
            )
            return False

    # Required traits
    for t in cond.required_traits:
        if t not in traits:
            return False

    # Forbidden traits
    for t in cond.forbidden_traits:
        if t in traits:
            return False

    return True


def find_matching_dialogues(
    dialogues: list[dict[str, Any]],
    context: str,
    milano: dict[str, int],
    traits: list[str],
    convivenza: str | None = None,
) -> list[dict[str, Any]]:
    """Return dialogues that match the provided context and actor state.

    The returned list contains dialogue dicts from the original JSON that
    have at least one line whose condition matches. Lines themselves are not
    filtered here; caller can inspect `dialogue['lines']` and evaluate
    per-line conditions if needed.
    """
    matches: list[dict[str, Any]] = []

    for dlg in dialogues:
        if dlg.get("context") != context:
            continue

        # If any line has a matching condition, include the dialogue
        lines = dlg.get("lines", [])
        for line in lines:
            cond_raw = line.get("condition", {}) or {}
            cond = _normalize_condition(cond_raw)
            if _condition_matches(cond, milano, traits, convivenza):
                matches.append(dlg)
                break

    return matches


if __name__ == "__main__":
    # Quick CLI smoke test
    try:
        ds = load_dialogues("data/dialogues_social.json")
        print("Loaded dialogues:", len(ds))
    except Exception as e:
        print("Error loading dialogues:", e)
"""
Dialogue System - Context-Aware, Stats-Gated Conversations.

Manages dialogues based on:
- Convivenza level between characters
- M.I.L.A.N.O. stats
- Traits compatibility
- Current context (dirty table, noise, food quality, etc.)
"""

from dataclasses import dataclass, field
from enum import IntEnum
from pathlib import Path

from systems.social_system import ConvivenzaLevel

try:
    import yaml  # type: ignore[import-untyped]
except Exception as e:  # pragma: no cover - optional dependency
    yaml = None
    logger.debug("PyYAML not available: %s", e)


class DialogueContext(IntEnum):
    """9 types of dialogue contexts."""

    DIRTY_TABLE = 0
    EMPTY_FRIDGE = 1
    NOISE_COMPLAINT = 2
    FOOD_QUALITY = 3
    BATHROOM_WAIT = 4
    FACTION_OFFER = 5
    PERSONAL_SPACE = 6
    GREETING = 7
    CONFLICT = 8


@dataclass
class DialogueCondition:
    """Conditions that must be met for a dialogue line to appear."""

    # MILANO stats requirements
    min_stat: dict[str, int] = field(default_factory=dict)
    max_stat: dict[str, int] = field(default_factory=dict)

    # Convivenza level requirements
    min_convivenza: ConvivenzaLevel | None = None
    max_convivenza: ConvivenzaLevel | None = None

    # Trait requirements
    required_traits: set[str] = field(default_factory=set)
    forbidden_traits: set[str] = field(default_factory=set)

    # Context requirements
    required_context: DialogueContext | None = None

    def check(
        self,
        speaker_milano: dict[str, int],
        speaker_traits: list[str],
        convivenza: ConvivenzaLevel,
        context: DialogueContext,
    ) -> bool:
        """Check if all conditions are met."""

        # Check min stats
        for stat_key, min_val in self.min_stat.items():
            if speaker_milano.get(stat_key, 0) < min_val:
                return False

        # Check max stats
        for stat_key, max_val in self.max_stat.items():
            if speaker_milano.get(stat_key, 10) > max_val:
                return False

        # Check convivenza level
        if self.min_convivenza and convivenza < self.min_convivenza:
            return False
        if self.max_convivenza and convivenza > self.max_convivenza:
            return False

        # Check required traits
        if self.required_traits:
            if not any(t in speaker_traits for t in self.required_traits):
                return False

        # Check forbidden traits
        if self.forbidden_traits:
            if any(t in speaker_traits for t in self.forbidden_traits):
                return False

        # Check context
        if self.required_context and context != self.required_context:
            return False

        return True


@dataclass
class DialogueOption:
    """A single dialogue line with conditions and effects."""

    text: str
    speaker_name: str
    condition: DialogueCondition = field(default_factory=DialogueCondition)

    # Effects on relationship
    affinity_delta: float = 0.0
    frustration_delta: float = 0.0

    def can_trigger(
        self,
        speaker_milano: dict[str, int],
        speaker_traits: list[str],
        convivenza: ConvivenzaLevel,
        context: DialogueContext,
    ) -> bool:
        """Check if this dialogue can be triggered."""
        return self.condition.check(speaker_milano, speaker_traits, convivenza, context)


@dataclass
class DialogueChain:
    """A complete dialogue sequence with multiple lines."""

    dialogue_id: str
    context: DialogueContext
    lines: list[DialogueOption] = field(default_factory=list)

    # Global trigger condition (applies to entire chain)
    trigger_condition: DialogueCondition = field(default_factory=DialogueCondition)

    def get_available_lines(
        self,
        speaker_milano: dict[str, int],
        speaker_traits: list[str],
        convivenza: ConvivenzaLevel,
        context: DialogueContext,
    ) -> list[DialogueOption]:
        """Get all lines that can be triggered given current state."""

        # Check global trigger
        if not self.trigger_condition.check(speaker_milano, speaker_traits, convivenza, context):
            return []

        # Filter lines by individual conditions
        available = [
            line
            for line in self.lines
            if line.can_trigger(speaker_milano, speaker_traits, convivenza, context)
        ]

        return available


# ===================================================================
# DIALOGUE LIBRARY (56 dialogues total - 7 archetipi × 8 contesti)
# ===================================================================

DIALOGUES: list[DialogueChain] = [
    # ===============================================================
    # 1. DIRTY_TABLE CONTEXT (8 dialogues)
    # ===============================================================
    DialogueChain(
        dialogue_id="dirty_table_meticulous_questionable",
        context=DialogueContext.DIRTY_TABLE,
        trigger_condition=DialogueCondition(
            required_traits={"Meticoloso"},
            max_convivenza=ConvivenzaLevel.QUESTIONABLE,
        ),
        lines=[
            DialogueOption(
                text="La tua mancanza di rispetto per l'ordine è notevole.",
                speaker_name="Federica",
                affinity_delta=-5.0,
                frustration_delta=8.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="dirty_table_meticulous_civil",
        context=DialogueContext.DIRTY_TABLE,
        trigger_condition=DialogueCondition(
            required_traits={"Meticoloso"},
            min_convivenza=ConvivenzaLevel.CIVIL,
            max_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Potremmo pulire insieme dopo cena?",
                speaker_name="Federica",
                affinity_delta=0.0,
                frustration_delta=3.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="dirty_table_meticulous_pleasant",
        context=DialogueContext.DIRTY_TABLE,
        trigger_condition=DialogueCondition(
            required_traits={"Meticoloso"},
            min_convivenza=ConvivenzaLevel.PLEASANT,
        ),
        lines=[
            DialogueOption(
                text="Grazie per aver pulito il tavolo, apprezzo molto.",
                speaker_name="Federica",
                affinity_delta=5.0,
                frustration_delta=-5.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="dirty_table_disorderly",
        context=DialogueContext.DIRTY_TABLE,
        trigger_condition=DialogueCondition(
            required_traits={"Disordinato"},
        ),
        lines=[
            DialogueOption(
                text="Un po' di disordine non ha mai ucciso nessuno.",
                speaker_name="Nadia",
                affinity_delta=-3.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="dirty_table_germophobic",
        context=DialogueContext.DIRTY_TABLE,
        trigger_condition=DialogueCondition(
            required_traits={"Germofobico"},
        ),
        lines=[
            DialogueOption(
                text="Questo tavolo è un covo di batteri! Devo pulire.",
                speaker_name="Elena",
                affinity_delta=-6.0,
                frustration_delta=10.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="dirty_table_loner",
        context=DialogueContext.DIRTY_TABLE,
        trigger_condition=DialogueCondition(
            required_traits={"Loner"},
            max_convivenza=ConvivenzaLevel.UNCIVIL,
        ),
        lines=[
            DialogueOption(
                text="Non è colpa mia se vivete come maiali.",
                speaker_name="Gigi",
                affinity_delta=-8.0,
                frustration_delta=5.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="dirty_table_leadership_mediation",
        context=DialogueContext.DIRTY_TABLE,
        trigger_condition=DialogueCondition(
            min_stat={"L": 6},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Organizziamo turni? Funziona meglio per tutti.",
                speaker_name="PLAYER",
                affinity_delta=4.0,
                frustration_delta=-3.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="dirty_table_lazy_parasite",
        context=DialogueContext.DIRTY_TABLE,
        trigger_condition=DialogueCondition(
            required_traits={"Parassita", "Pigro"},
        ),
        lines=[
            DialogueOption(
                text="Qualcun altro pulirà, lo fa sempre.",
                speaker_name="Marco",
                affinity_delta=-7.0,
                frustration_delta=-1.0,
            ),
        ],
    ),
    # ===============================================================
    # 2. FOOD_QUALITY CONTEXT (6 dialogues)
    # ===============================================================
    DialogueChain(
        dialogue_id="food_gourmet_low_quality",
        context=DialogueContext.FOOD_QUALITY,
        trigger_condition=DialogueCondition(
            required_traits={"Gourmet"},
            max_convivenza=ConvivenzaLevel.QUESTIONABLE,
        ),
        lines=[
            DialogueOption(
                text="Questa roba è spazzatura! Non si può mangiare.",
                speaker_name="Andrea",
                affinity_delta=-8.0,
                frustration_delta=10.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="food_gourmet_high_quality",
        context=DialogueContext.FOOD_QUALITY,
        trigger_condition=DialogueCondition(
            required_traits={"Gourmet"},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Finalmente qualcuno che sa cucinare! Sublime.",
                speaker_name="Andrea",
                affinity_delta=8.0,
                frustration_delta=-8.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="food_metabolism_fast",
        context=DialogueContext.FOOD_QUALITY,
        trigger_condition=DialogueCondition(
            required_traits={"Metabolismo Rapido"},
        ),
        lines=[
            DialogueOption(
                text="Ho sempre fame... serve più cibo in frigo.",
                speaker_name="PLAYER",
                affinity_delta=0.0,
                frustration_delta=5.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="food_intuito_cooking_unlock",
        context=DialogueContext.FOOD_QUALITY,
        trigger_condition=DialogueCondition(
            min_stat={"I": 7},
        ),
        lines=[
            DialogueOption(
                text="Ho capito! Basta aggiustare le spezie.",
                speaker_name="PLAYER",
                affinity_delta=5.0,
                frustration_delta=-5.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="food_minimalist_simple",
        context=DialogueContext.FOOD_QUALITY,
        trigger_condition=DialogueCondition(
            required_traits={"Minimalist"},
        ),
        lines=[
            DialogueOption(
                text="Cibo semplice è cibo buono. Meno è meglio.",
                speaker_name="Federica",
                affinity_delta=2.0,
                frustration_delta=-3.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="food_health_conscious",
        context=DialogueContext.FOOD_QUALITY,
        trigger_condition=DialogueCondition(
            required_traits={"Salutista"},
        ),
        lines=[
            DialogueOption(
                text="Troppi grassi. Dovremmo mangiare più verdure.",
                speaker_name="Elena",
                affinity_delta=-2.0,
                frustration_delta=4.0,
            ),
        ],
    ),
    # ===============================================================
    # 3. NOISE_COMPLAINT CONTEXT (6 dialogues)
    # ===============================================================
    DialogueChain(
        dialogue_id="noise_rumoroso_belligerant",
        context=DialogueContext.NOISE_COMPLAINT,
        trigger_condition=DialogueCondition(
            required_traits={"Rumoroso"},
            max_convivenza=ConvivenzaLevel.UNCIVIL,
        ),
        lines=[
            DialogueOption(
                text="È casa mia, faccio quello che voglio!",
                speaker_name="Luca",
                affinity_delta=-10.0,
                frustration_delta=3.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="noise_sensible",
        context=DialogueContext.NOISE_COMPLAINT,
        trigger_condition=DialogueCondition(
            required_traits={"Sensibile al Rumore"},
        ),
        lines=[
            DialogueOption(
                text="Per favore... il rumore mi distrugge i nervi.",
                speaker_name="PLAYER",
                affinity_delta=-4.0,
                frustration_delta=8.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="noise_insomniac",
        context=DialogueContext.NOISE_COMPLAINT,
        trigger_condition=DialogueCondition(
            required_traits={"Insonne"},
        ),
        lines=[
            DialogueOption(
                text="Sono le 3 di notte e c'è ancora casino?",
                speaker_name="PLAYER",
                affinity_delta=-6.0,
                frustration_delta=10.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="noise_pacifist_mediation",
        context=DialogueContext.NOISE_COMPLAINT,
        trigger_condition=DialogueCondition(
            required_traits={"Pacifista"},
            min_stat={"L": 5},
        ),
        lines=[
            DialogueOption(
                text="Compromesso: musica bassa dopo le 22?",
                speaker_name="Matteo",
                affinity_delta=3.0,
                frustration_delta=-5.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="noise_passive_aggressive",
        context=DialogueContext.NOISE_COMPLAINT,
        trigger_condition=DialogueCondition(
            required_traits={"Passivo-Aggressiva"},
        ),
        lines=[
            DialogueOption(
                text="Ah, nessun problema... tanto non dormivo.",
                speaker_name="Luca",
                affinity_delta=-5.0,
                frustration_delta=6.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="noise_creative_inspiration",
        context=DialogueContext.NOISE_COMPLAINT,
        trigger_condition=DialogueCondition(
            required_traits={"Creativa"},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Il rumore mi ispira... suoni della città.",
                speaker_name="Nadia",
                affinity_delta=2.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    # ===============================================================
    # 4. BATHROOM_WAIT CONTEXT (5 dialogues)
    # ===============================================================
    DialogueChain(
        dialogue_id="bathroom_weak_bladder",
        context=DialogueContext.BATHROOM_WAIT,
        trigger_condition=DialogueCondition(
            required_traits={"Vescica Debole"},
        ),
        lines=[
            DialogueOption(
                text="SBRIGATI! Non posso aspettare ancora!",
                speaker_name="PLAYER",
                affinity_delta=-7.0,
                frustration_delta=12.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="bathroom_serial_occupier",
        context=DialogueContext.BATHROOM_WAIT,
        trigger_condition=DialogueCondition(
            required_traits={"Occupatore Seriale"},
        ),
        lines=[
            DialogueOption(
                text="Scusa, mi serve ancora mezz'ora... meditando.",
                speaker_name="PLAYER",
                affinity_delta=-9.0,
                frustration_delta=2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="bathroom_germophobic_clean",
        context=DialogueContext.BATHROOM_WAIT,
        trigger_condition=DialogueCondition(
            required_traits={"Germofobico"},
        ),
        lines=[
            DialogueOption(
                text="Prima devo disinfettare TUTTO. Aspetta.",
                speaker_name="Elena",
                affinity_delta=-5.0,
                frustration_delta=7.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="bathroom_patient_civil",
        context=DialogueContext.BATHROOM_WAIT,
        trigger_condition=DialogueCondition(
            min_stat={"N": 7},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Nessun problema. Prenditi il tempo che serve.",
                speaker_name="PLAYER",
                affinity_delta=4.0,
                frustration_delta=2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="bathroom_territorial",
        context=DialogueContext.BATHROOM_WAIT,
        trigger_condition=DialogueCondition(
            required_traits={"Ribelle"},
            max_convivenza=ConvivenzaLevel.QUESTIONABLE,
        ),
        lines=[
            DialogueOption(
                text="Ho detto che è il MIO turno! Esci subito!",
                speaker_name="Luca",
                affinity_delta=-8.0,
                frustration_delta=9.0,
            ),
        ],
    ),
    # ===============================================================
    # 5. GREETING CONTEXT (7 dialogues)
    # ===============================================================
    DialogueChain(
        dialogue_id="greeting_intuito_high_tension",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            min_stat={"I": 6},
        ),
        lines=[
            DialogueOption(
                text="Ciao... sento tensione tra te e Matteo.",
                speaker_name="PLAYER",
                affinity_delta=3.0,
                frustration_delta=0.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="greeting_low_intuito",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            max_stat={"I": 3},
        ),
        lines=[
            DialogueOption(
                text="Ciao.",
                speaker_name="PLAYER",
                affinity_delta=0.0,
                frustration_delta=0.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="greeting_socievole_pleasant",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Socievole"},
            min_convivenza=ConvivenzaLevel.PLEASANT,
        ),
        lines=[
            DialogueOption(
                text="Ehi! Come va? Hai visto che bella giornata?",
                speaker_name="Sofia",
                affinity_delta=5.0,
                frustration_delta=-3.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="greeting_loner_avoid",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Loner"},
        ),
        lines=[
            DialogueOption(
                text="...",
                speaker_name="Gigi",
                affinity_delta=-2.0,
                frustration_delta=1.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="greeting_affectionate_brotherhood",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Affettuosa"},
            min_convivenza=ConvivenzaLevel.BROTHERHOOD,
        ),
        lines=[
            DialogueOption(
                text="Ciao amore! Ti va di fare colazione insieme?",
                speaker_name="Sofia",
                affinity_delta=8.0,
                frustration_delta=-5.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="greeting_emotiva_mood",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Emotiva"},
        ),
        lines=[
            DialogueOption(
                text="Ciao... oggi non mi sento bene. Scusami.",
                speaker_name="Sofia",
                affinity_delta=-1.0,
                frustration_delta=4.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="greeting_responsible_morning",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Responsabile"},
        ),
        lines=[
            DialogueOption(
                text="Buongiorno! Ho preparato il caffè per tutti.",
                speaker_name="Federica",
                affinity_delta=4.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    # ===============================================================
    # 6. FACTION_OFFER CONTEXT (4 dialogues)
    # ===============================================================
    DialogueChain(
        dialogue_id="faction_offer_brotherhood_leadership",
        context=DialogueContext.FACTION_OFFER,
        trigger_condition=DialogueCondition(
            min_stat={"L": 4},
            min_convivenza=ConvivenzaLevel.BROTHERHOOD,
        ),
        lines=[
            DialogueOption(
                text="Unisciti a noi. Insieme siamo più forti.",
                speaker_name="Viola",
                affinity_delta=10.0,
                frustration_delta=-8.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="faction_reject_loner",
        context=DialogueContext.FACTION_OFFER,
        trigger_condition=DialogueCondition(
            required_traits={"Loner", "Indipendente"},
        ),
        lines=[
            DialogueOption(
                text="No grazie, preferisco stare per conto mio.",
                speaker_name="Gigi",
                affinity_delta=-5.0,
                frustration_delta=2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="faction_manipulator_join",
        context=DialogueContext.FACTION_OFFER,
        trigger_condition=DialogueCondition(
            required_traits={"Manipolatore"},
            min_stat={"O": 7},
        ),
        lines=[
            DialogueOption(
                text="Interessante... dimmi di più sui 'vantaggi'.",
                speaker_name="Marco",
                affinity_delta=3.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="faction_pacifist_harmony",
        context=DialogueContext.FACTION_OFFER,
        trigger_condition=DialogueCondition(
            required_traits={"Pacifista"},
            min_convivenza=ConvivenzaLevel.PLEASANT,
        ),
        lines=[
            DialogueOption(
                text="Se serve a mantenere la pace, ci sto.",
                speaker_name="Matteo",
                affinity_delta=6.0,
                frustration_delta=-5.0,
            ),
        ],
    ),
    # ===============================================================
    # 7. PERSONAL_SPACE CONTEXT (5 dialogues)
    # ===============================================================
    DialogueChain(
        dialogue_id="personal_space_loner_violation",
        context=DialogueContext.PERSONAL_SPACE,
        trigger_condition=DialogueCondition(
            required_traits={"Loner"},
        ),
        lines=[
            DialogueOption(
                text="Esci dalla mia stanza. ADESSO.",
                speaker_name="Gigi",
                affinity_delta=-10.0,
                frustration_delta=12.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="personal_space_territorial_angry",
        context=DialogueContext.PERSONAL_SPACE,
        trigger_condition=DialogueCondition(
            required_traits={"Ribelle"},
            max_convivenza=ConvivenzaLevel.QUESTIONABLE,
        ),
        lines=[
            DialogueOption(
                text="Questo è il MIO spazio! Chi ti ha dato permesso?",
                speaker_name="Luca",
                affinity_delta=-9.0,
                frustration_delta=11.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="personal_space_socievole_welcome",
        context=DialogueContext.PERSONAL_SPACE,
        trigger_condition=DialogueCondition(
            required_traits={"Socievole"},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Entra pure! Mi fa piacere la compagnia.",
                speaker_name="Sofia",
                affinity_delta=5.0,
                frustration_delta=-3.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="personal_space_minimalist_clutter",
        context=DialogueContext.PERSONAL_SPACE,
        trigger_condition=DialogueCondition(
            required_traits={"Minimalist"},
        ),
        lines=[
            DialogueOption(
                text="Troppa roba qui dentro. Togliamola.",
                speaker_name="Federica",
                affinity_delta=-3.0,
                frustration_delta=5.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="personal_space_creative_studio",
        context=DialogueContext.PERSONAL_SPACE,
        trigger_condition=DialogueCondition(
            required_traits={"Creativa"},
            min_convivenza=ConvivenzaLevel.PLEASANT,
        ),
        lines=[
            DialogueOption(
                text="Guarda! Sto lavorando a un progetto. Che pensi?",
                speaker_name="Nadia",
                affinity_delta=6.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    # ===============================================================
    # 8. CONFLICT CONTEXT (6 dialogues)
    # ===============================================================
    DialogueChain(
        dialogue_id="conflict_belligerant_sabotage",
        context=DialogueContext.CONFLICT,
        trigger_condition=DialogueCondition(
            max_convivenza=ConvivenzaLevel.BELLIGERANT,
        ),
        lines=[
            DialogueOption(
                text="Sei il problema di questa casa! Sparisci!",
                speaker_name="PLAYER",
                affinity_delta=-15.0,
                frustration_delta=15.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="conflict_leadership_resolution",
        context=DialogueContext.CONFLICT,
        trigger_condition=DialogueCondition(
            min_stat={"L": 7},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Calma. Sediamoci e parliamone razionalmente.",
                speaker_name="Viola",
                affinity_delta=8.0,
                frustration_delta=-10.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="conflict_emotiva_breakdown",
        context=DialogueContext.CONFLICT,
        trigger_condition=DialogueCondition(
            required_traits={"Emotiva"},
        ),
        lines=[
            DialogueOption(
                text="Non ce la faccio più... è troppo per me!",
                speaker_name="Sofia",
                affinity_delta=-6.0,
                frustration_delta=10.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="conflict_pacifist_avoidance",
        context=DialogueContext.CONFLICT,
        trigger_condition=DialogueCondition(
            required_traits={"Pacifista"},
        ),
        lines=[
            DialogueOption(
                text="Non voglio litigare... lasciamo perdere.",
                speaker_name="Matteo",
                affinity_delta=2.0,
                frustration_delta=-5.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="conflict_rebellious_escalation",
        context=DialogueContext.CONFLICT,
        trigger_condition=DialogueCondition(
            required_traits={"Ribelle"},
            max_convivenza=ConvivenzaLevel.UNCIVIL,
        ),
        lines=[
            DialogueOption(
                text="Vuoi il conflitto? Bene, ce l'avrai!",
                speaker_name="Luca",
                affinity_delta=-12.0,
                frustration_delta=8.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="conflict_opportunist_deflect",
        context=DialogueContext.CONFLICT,
        trigger_condition=DialogueCondition(
            required_traits={"Opportunista"},
            min_stat={"O": 6},
        ),
        lines=[
            DialogueOption(
                text="Non è colpa mia... è stato qualcun altro.",
                speaker_name="Marco",
                affinity_delta=-7.0,
                frustration_delta=3.0,
            ),
        ],
    ),
    # ===============================================================
    # 9. EMPTY_FRIDGE CONTEXT (4 dialogues)
    # ===============================================================
    DialogueChain(
        dialogue_id="empty_fridge_gourmet_angry",
        context=DialogueContext.EMPTY_FRIDGE,
        trigger_condition=DialogueCondition(
            required_traits={"Gourmet"},
        ),
        lines=[
            DialogueOption(
                text="VUOTO?! Come faccio a cucinare senza ingredienti?",
                speaker_name="Andrea",
                affinity_delta=-5.0,
                frustration_delta=12.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="empty_fridge_parasite_entitled",
        context=DialogueContext.EMPTY_FRIDGE,
        trigger_condition=DialogueCondition(
            required_traits={"Parassita"},
        ),
        lines=[
            DialogueOption(
                text="Chi doveva fare la spesa? Io non lo faccio mai.",
                speaker_name="Marco",
                affinity_delta=-8.0,
                frustration_delta=2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="empty_fridge_responsible_solution",
        context=DialogueContext.EMPTY_FRIDGE,
        trigger_condition=DialogueCondition(
            required_traits={"Responsabile"},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Faccio io la spesa oggi. Mandate una lista.",
                speaker_name="Viola",
                affinity_delta=7.0,
                frustration_delta=-4.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="empty_fridge_minimalist_ok",
        context=DialogueContext.EMPTY_FRIDGE,
        trigger_condition=DialogueCondition(
            required_traits={"Minimalist"},
        ),
        lines=[
            DialogueOption(
                text="Meno cibo, meno sprechi. Va bene così.",
                speaker_name="Federica",
                affinity_delta=1.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    # ===============================================================
    # 10. PROTAGONIST-SPECIFIC DIALOGUES (30 dialogues for 10 archetypes)
    # ===============================================================
    # --- L'OMBRA (Gigi) ---
    DialogueChain(
        dialogue_id="gigi_ombra_privacy_01",
        context=DialogueContext.PERSONAL_SPACE,
        trigger_condition=DialogueCondition(
            required_traits={"Loner", "Indipendente"},
        ),
        lines=[
            DialogueOption(
                text="Lasciami in pace. Ho bisogno di stare da solo.",
                speaker_name="Gigi",
                affinity_delta=-2.0,
                frustration_delta=1.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="gigi_ombra_greeting_02",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Loner"},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Piacere vederti. Come stai?",
                speaker_name="Gigi",
                affinity_delta=1.0,
                frustration_delta=-1.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="gigi_ombra_isolation_03",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Loner"},
            max_convivenza=ConvivenzaLevel.QUESTIONABLE,
        ),
        lines=[
            DialogueOption(
                text="Preferisco stare da solo. Non mi importa degli altri.",
                speaker_name="Gigi",
                affinity_delta=-3.0,
                frustration_delta=0.0,
            ),
        ],
    ),
    # --- IL VAMPIRO SOCIALE (Sofia) ---
    DialogueChain(
        dialogue_id="sofia_vampiro_attention_04",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Socievole", "Affettuosa"},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Ciao! Che noia essere qui da sola. Vuoi parlare?",
                speaker_name="Sofia",
                affinity_delta=3.0,
                frustration_delta=-1.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="sofia_vampiro_loneliness_05",
        context=DialogueContext.CONFLICT,
        trigger_condition=DialogueCondition(
            required_traits={"Socievole"},
            max_convivenza=ConvivenzaLevel.QUESTIONABLE,
        ),
        lines=[
            DialogueOption(
                text="Mi sento sola e ignorata. Non è giusto!",
                speaker_name="Sofia",
                affinity_delta=-4.0,
                frustration_delta=2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="sofia_vampiro_affection_06",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Affettuosa"},
            min_convivenza=ConvivenzaLevel.PLEASANT,
        ),
        lines=[
            DialogueOption(
                text="Mi piace quando sei qui. Mi sento al sicuro con te!",
                speaker_name="Sofia",
                affinity_delta=5.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    # --- IL MOTORE (Federica) ---
    DialogueChain(
        dialogue_id="federica_motore_organization_07",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Meticoloso", "Responsabile"},
        ),
        lines=[
            DialogueOption(
                text="Mi piace quando tutto è organizzato. Fa bene all'anima.",
                speaker_name="Federica",
                affinity_delta=2.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="federica_motore_duty_08",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Responsabile"},
            min_stat={"M": 7},
        ),
        lines=[
            DialogueOption(
                text="Dobbiamo organizzarci meglio se vogliamo vivere bene.",
                speaker_name="Federica",
                affinity_delta=1.0,
                frustration_delta=-1.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="federica_motore_clean_09",
        context=DialogueContext.DIRTY_TABLE,
        trigger_condition=DialogueCondition(
            required_traits={"Meticoloso"},
            min_convivenza=ConvivenzaLevel.PLEASANT,
        ),
        lines=[
            DialogueOption(
                text="Grazie per aver pulito! Apprezzo davvero.",
                speaker_name="Federica",
                affinity_delta=5.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    # --- L'EDONISTA (Andrea) ---
    DialogueChain(
        dialogue_id="andrea_edonista_food_10",
        context=DialogueContext.FOOD_QUALITY,
        trigger_condition=DialogueCondition(
            required_traits={"Gourmet"},
        ),
        lines=[
            DialogueOption(
                text="Finalmente qualità! Questo è cibo vero!",
                speaker_name="Andrea",
                affinity_delta=8.0,
                frustration_delta=-3.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="andrea_edonista_comfort_11",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Pigro"},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="La vita è troppo breve per soffrire. Cerchiamo il piacere!",
                speaker_name="Andrea",
                affinity_delta=2.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="andrea_edonista_slacking_12",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Creativa"},
            min_convivenza=ConvivenzaLevel.PLEASANT,
        ),
        lines=[
            DialogueOption(
                text="Ho creato qualcosa di nuovo. Vuoi vederlo?",
                speaker_name="Andrea",
                affinity_delta=3.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    # --- IL MEDIATORE (Valentina) ---
    DialogueChain(
        dialogue_id="valentina_mediatore_peace_13",
        context=DialogueContext.CONFLICT,
        trigger_condition=DialogueCondition(
            required_traits={"Pacifista"},
            min_stat={"L": 7},
        ),
        lines=[
            DialogueOption(
                text="Calma. Sediamoci e parliamone razionalmente.",
                speaker_name="Valentina",
                affinity_delta=5.0,
                frustration_delta=-3.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="valentina_mediatore_harmony_14",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Affettuosa", "Pacifista"},
        ),
        lines=[
            DialogueOption(
                text="Mi piace quando tutti vanno d'accordo.",
                speaker_name="Valentina",
                affinity_delta=2.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="valentina_mediatore_leadership_15",
        context=DialogueContext.FACTION_OFFER,
        trigger_condition=DialogueCondition(
            required_traits={"Responsabile"},
            min_stat={"L": 8},
            min_convivenza=ConvivenzaLevel.PLEASANT,
        ),
        lines=[
            DialogueOption(
                text="Vogliamo formare un gruppo per mantenere la pace?",
                speaker_name="Valentina",
                affinity_delta=5.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    # --- IL TERRITORIALE (Luca) ---
    DialogueChain(
        dialogue_id="luca_territoriale_space_16",
        context=DialogueContext.PERSONAL_SPACE,
        trigger_condition=DialogueCondition(
            required_traits={"Ribelle", "Rumoroso"},
        ),
        lines=[
            DialogueOption(
                text="Questo è il MIO spazio! Stai fuori!",
                speaker_name="Luca",
                affinity_delta=-5.0,
                frustration_delta=2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="luca_territoriale_rebellion_17",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Ribelle"},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Nessuno mi dice cosa fare. Sono libero!",
                speaker_name="Luca",
                affinity_delta=0.0,
                frustration_delta=1.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="luca_territoriale_noise_18",
        context=DialogueContext.NOISE_COMPLAINT,
        trigger_condition=DialogueCondition(
            required_traits={"Rumoroso"},
        ),
        lines=[
            DialogueOption(
                text="Se il rumore ti disturba, puoi andartene!",
                speaker_name="Luca",
                affinity_delta=-4.0,
                frustration_delta=2.0,
            ),
        ],
    ),
    # --- IL CATALIZZATORE (Elena) ---
    DialogueChain(
        dialogue_id="elena_catalizzatore_morale_19",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Ottimista", "Salutista"},
        ),
        lines=[
            DialogueOption(
                text="Che giornata meravigliosa! La vita è bella, vero?",
                speaker_name="Elena",
                affinity_delta=3.0,
                frustration_delta=-3.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="elena_catalizzatore_health_20",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Salutista"},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Mangia bene e cura la tua salute! Il corpo è un tempio.",
                speaker_name="Elena",
                affinity_delta=2.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="elena_catalizzatore_support_21",
        context=DialogueContext.CONFLICT,
        trigger_condition=DialogueCondition(
            required_traits={"Socievole", "Ottimista"},
        ),
        lines=[
            DialogueOption(
                text="Non ti preoccupare, supereremo questo insieme!",
                speaker_name="Elena",
                affinity_delta=4.0,
                frustration_delta=-3.0,
            ),
        ],
    ),
    # --- IL SOGNATORE (Davide) ---
    DialogueChain(
        dialogue_id="davide_sognatore_creative_22",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Creativa", "Emotiva"},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Hai mai pensato a come potremmo fare le cose in modo diverso?",
                speaker_name="Davide",
                affinity_delta=2.0,
                frustration_delta=-1.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="davide_sognatore_adventure_23",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Avventuriero"},
        ),
        lines=[
            DialogueOption(
                text="La vita è un'avventura! Facciamo qualcosa di folle!",
                speaker_name="Davide",
                affinity_delta=3.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="davide_sognatore_inspiration_24",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Creativa"},
            min_convivenza=ConvivenzaLevel.PLEASANT,
        ),
        lines=[
            DialogueOption(
                text="Credi nei tuoi sogni. Puoi realizzare qualsiasi cosa!",
                speaker_name="Davide",
                affinity_delta=3.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    # --- IL PRAGMATICO (Giuseppe) ---
    DialogueChain(
        dialogue_id="giuseppe_pragmatico_efficiency_25",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Minimalist", "Responsabile"},
        ),
        lines=[
            DialogueOption(
                text="Perché sprecare risorse? Dobbiamo essere efficienti.",
                speaker_name="Giuseppe",
                affinity_delta=1.0,
                frustration_delta=-1.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="giuseppe_pragmatico_planning_26",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Responsabile"},
            min_stat={"M": 7},
        ),
        lines=[
            DialogueOption(
                text="Una buona pianificazione evita molti problemi.",
                speaker_name="Giuseppe",
                affinity_delta=1.0,
                frustration_delta=-1.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="giuseppe_pragmatico_wisdom_27",
        context=DialogueContext.CONFLICT,
        trigger_condition=DialogueCondition(
            required_traits={"Atletico"},
            min_convivenza=ConvivenzaLevel.PLEASANT,
        ),
        lines=[
            DialogueOption(
                text="La mia esperienza mi insegna che la pazienza è la miglior soluzione.",
                speaker_name="Giuseppe",
                affinity_delta=3.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    # --- LA LEADER (Alessandra) ---
    DialogueChain(
        dialogue_id="alessandra_leader_authority_28",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Responsabile", "Ambiziosa"},
            min_stat={"L": 9},
        ),
        lines=[
            DialogueOption(
                text="Le cose funzionano meglio quando c'è leadership.",
                speaker_name="Alessandra",
                affinity_delta=3.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="alessandra_leader_faction_29",
        context=DialogueContext.FACTION_OFFER,
        trigger_condition=DialogueCondition(
            required_traits={"Ambiziosa"},
            min_stat={"L": 9, "A": 8},
            min_convivenza=ConvivenzaLevel.PLEASANT,
        ),
        lines=[
            DialogueOption(
                text="Unisciti a noi e creeremo qualcosa di straordinario!",
                speaker_name="Alessandra",
                affinity_delta=6.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    DialogueChain(
        dialogue_id="alessandra_leader_strategy_30",
        context=DialogueContext.GREETING,
        trigger_condition=DialogueCondition(
            required_traits={"Socievole", "Ambiziosa"},
        ),
        lines=[
            DialogueOption(
                text="Abbiamo un grande potenziale qui. Facciamo un piano.",
                speaker_name="Alessandra",
                affinity_delta=2.0,
                frustration_delta=-1.0,
            ),
        ],
    ),
    # ===============================================================
    # MISSING ARCHETYPE COMBINATIONS (9 additional dialogues)
    # ===============================================================
    # --- L'EDONISTA - EMPTY_FRIDGE CONTEXT ---
    DialogueChain(
        dialogue_id="edonista_empty_fridge_47",
        context=DialogueContext.EMPTY_FRIDGE,
        trigger_condition=DialogueCondition(
            required_traits={"Gourmet"},
        ),
        lines=[
            DialogueOption(
                text="Senza ingredienti buoni non riesco a creare meraviglie culinarie!",
                speaker_name="Andrea",
                affinity_delta=-4.0,
                frustration_delta=8.0,
            ),
        ],
    ),
    # --- L'EDONISTA - BATHROOM_WAIT CONTEXT ---
    DialogueChain(
        dialogue_id="edonista_bathroom_wait_48",
        context=DialogueContext.BATHROOM_WAIT,
        trigger_condition=DialogueCondition(
            required_traits={"Creativa"},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Mi serve una doccia rilassante. Fretta non mi aiuta.",
                speaker_name="Elena",
                affinity_delta=-1.0,
                frustration_delta=3.0,
            ),
        ],
    ),
    # --- IL PARASSITA - NOISE_COMPLAINT CONTEXT ---
    DialogueChain(
        dialogue_id="parassita_noise_complaint_49",
        context=DialogueContext.NOISE_COMPLAINT,
        trigger_condition=DialogueCondition(
            required_traits={"Parassita"},
            min_convivenza=ConvivenzaLevel.UNCIVIL,
        ),
        lines=[
            DialogueOption(
                text="Che vi lamentate sempre? Non è colpa mia se gli altri fanno baccano!",
                speaker_name="Marco",
                affinity_delta=-7.0,
                frustration_delta=4.0,
            ),
        ],
    ),
    # --- IL PARASSITA - FACTION_OFFER CONTEXT ---
    DialogueChain(
        dialogue_id="parassita_faction_offer_50",
        context=DialogueContext.FACTION_OFFER,
        trigger_condition=DialogueCondition(
            required_traits={"Parassita"},
            max_convivenza=ConvivenzaLevel.QUESTIONABLE,
        ),
        lines=[
            DialogueOption(
                text="Mi conviene? Posso ricavare vantaggi? Allora mi interessa!",
                speaker_name="Marco",
                affinity_delta=-1.0,
                frustration_delta=0.0,
            ),
        ],
    ),
    # --- IL MEDIATORE - EMPTY_FRIDGE CONTEXT ---
    DialogueChain(
        dialogue_id="mediatore_empty_fridge_51",
        context=DialogueContext.EMPTY_FRIDGE,
        trigger_condition=DialogueCondition(
            required_traits={"Pacifista", "Affettuosa"},
            min_stat={"L": 6},
        ),
        lines=[
            DialogueOption(
                text="Organizziamo una lista comune. Così tutti possiamo avere quello che serve.",
                speaker_name="Valentina",
                affinity_delta=5.0,
                frustration_delta=-3.0,
            ),
        ],
    ),
    # --- IL MEDIATORE - PERSONAL_SPACE CONTEXT ---
    DialogueChain(
        dialogue_id="mediatore_personal_space_52",
        context=DialogueContext.PERSONAL_SPACE,
        trigger_condition=DialogueCondition(
            required_traits={"Pacifista"},
            min_convivenza=ConvivenzaLevel.PLEASANT,
        ),
        lines=[
            DialogueOption(
                text="Il tuo spazio è importante per te. Io lo rispetto sempre.",
                speaker_name="Valentina",
                affinity_delta=3.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    # --- IL TERRITORIALE - EMPTY_FRIDGE CONTEXT ---
    DialogueChain(
        dialogue_id="territoriale_empty_fridge_53",
        context=DialogueContext.EMPTY_FRIDGE,
        trigger_condition=DialogueCondition(
            required_traits={"Territoriale"},
            max_convivenza=ConvivenzaLevel.QUESTIONABLE,
        ),
        lines=[
            DialogueOption(
                text="Chi ha mangiato le mie cose? Il frigo è COMUNEMENTE MIO!",
                speaker_name="Luca",
                affinity_delta=-6.0,
                frustration_delta=7.0,
            ),
        ],
    ),
    # --- IL CATALIZZATORE - EMPTY_FRIDGE CONTEXT ---
    DialogueChain(
        dialogue_id="catalizzatore_empty_fridge_54",
        context=DialogueContext.EMPTY_FRIDGE,
        trigger_condition=DialogueCondition(
            required_traits={"Salutista", "Socievole"},
        ),
        lines=[
            DialogueOption(
                text="Che opportunità! Organizziamo una spesa salutista per tutti!",
                speaker_name="Elena",
                affinity_delta=4.0,
                frustration_delta=-2.0,
            ),
        ],
    ),
    # --- IL CATALIZZATORE - BATHROOM_WAIT CONTEXT ---
    DialogueChain(
        dialogue_id="catalizzatore_bathroom_wait_55",
        context=DialogueContext.BATHROOM_WAIT,
        trigger_condition=DialogueCondition(
            required_traits={"Salutista"},
            min_convivenza=ConvivenzaLevel.CIVIL,
        ),
        lines=[
            DialogueOption(
                text="Mentre aspetti, potremmo fare un po' di stretching insieme!",
                speaker_name="Elena",
                affinity_delta=2.0,
                frustration_delta=-4.0,
            ),
        ],
    ),
    # --- L'OMBRA - CONFLICT CONTEXT (MISSING) ---
    DialogueChain(
        dialogue_id="ombra_conflict_56",
        context=DialogueContext.CONFLICT,
        trigger_condition=DialogueCondition(
            required_traits={"Loner"},
            max_convivenza=ConvivenzaLevel.BELLIGERANT,
        ),
        lines=[
            DialogueOption(
                text="Non voglio far parte di questo caos. Voglio solo stare da solo.",
                speaker_name="Gigi",
                affinity_delta=-8.0,
                frustration_delta=6.0,
            ),
        ],
    ),
]


# ===================================================================
# DIALOGUE SYSTEM
# ===================================================================


class DialogueSystem:
    """
    Manages dialogue triggering, selection, and effects application.
    """

    def __init__(self) -> None:
        """Initialize dialogue system."""
        self.dialogues = DIALOGUES
        self.dialogue_cooldown: dict[str, int] = {}
        # Attempt to load external dialogues YAML (optional)
        try:
            self._load_external_dialogues()
        except Exception as e:
            # External dialogues are optional; log unexpected errors for diagnosis
            logger.exception(
                "Unexpected error loading external dialogues (optional): %s", e, exc_info=True
            )

    def _parse_condition(self, data: dict[str, Any]) -> DialogueCondition:
        """Parse a dict into a DialogueCondition."""
        cond = DialogueCondition()

        # Stats
        if not data:
            return cond

        min_stat = data.get("min_stat") or data.get("minStat")
        max_stat = data.get("max_stat") or data.get("maxStat")
        if isinstance(min_stat, dict):
            cond.min_stat = {str(k): int(v) for k, v in min_stat.items()}
        if isinstance(max_stat, dict):
            cond.max_stat = {str(k): int(v) for k, v in max_stat.items()}

        # Convivenza shorthand (single key)
        conv = data.get("convivenza") or data.get("convivenza_level")
        if conv:
            try:
                conv_name = str(conv).upper()
                cond.min_convivenza = ConvivenzaLevel[conv_name]
            except Exception as e:
                logger.debug("Failed parsing convivenza '%s': %s", conv, e, exc_info=True)

        # Trait lists
        req_traits = data.get("required_traits") or data.get("requiredTraits")
        if isinstance(req_traits, (list, set)):
            cond.required_traits = set(str(t) for t in req_traits)

        forb_traits = data.get("forbidden_traits") or data.get("forbiddenTraits")
        if isinstance(forb_traits, (list, set)):
            cond.forbidden_traits = set(str(t) for t in forb_traits)

        # Context handled elsewhere
        return cond

    def _load_external_dialogues(self) -> None:
        """Load additional dialogues from data/dialogues_social_ecosystem.yaml.

        This is optional and requires PyYAML. If absent, this function exits.
        """
        if yaml is None:
            return

        p = Path("data") / "dialogues_social_ecosystem.yaml"
        if not p.exists():
            return

        with p.open("r", encoding="utf-8") as fh:
            raw = yaml.safe_load(fh)

        if not isinstance(raw, list):
            return

        extra_chains: list[DialogueChain] = []
        for entry in raw:
            try:
                did = entry.get("DIALOGUE_ID") or entry.get("dialogue_id")
                ctx = entry.get("CONTEXT") or entry.get("context")
                if not did or not ctx:
                    continue

                try:
                    context_enum = DialogueContext[ctx]
                except Exception as e:
                    # Try uppercase replacement
                    try:
                        context_enum = DialogueContext[ctx.upper()]
                    except Exception as e2:
                        logger.debug(
                            "Failed to resolve DialogueContext for %s: %s / %s",
                            ctx,
                            e,
                            e2,
                            exc_info=True,
                        )
                        raise

                # Chain-level trigger
                chain_cond = self._parse_condition(
                    entry.get("CONDITION") or entry.get("condition") or {}
                )

                lines_raw = entry.get("LINES") or entry.get("lines") or []
                lines: list[DialogueOption] = []
                for lr in lines_raw:
                    text = lr.get("TEXT") or lr.get("text") or ""
                    speaker = lr.get("SPEAKER") or lr.get("speaker") or ""
                    cond = self._parse_condition(lr.get("CONDITION") or lr.get("condition") or {})
                    affinity = float(lr.get("AFFINITY_DELTA") or lr.get("affinity_delta") or 0.0)
                    frustration = float(
                        lr.get("FRUSTRATION_DELTA") or lr.get("frustration_delta") or 0.0
                    )

                    lines.append(
                        DialogueOption(
                            text=text,
                            speaker_name=speaker,
                            condition=cond,
                            affinity_delta=affinity,
                            frustration_delta=frustration,
                        )
                    )

                chain = DialogueChain(
                    dialogue_id=str(did),
                    context=context_enum,
                    lines=lines,
                    trigger_condition=chain_cond,
                )
                extra_chains.append(chain)
            except Exception as e:
                # Skip malformed entries but log for visibility
                logger.exception(
                    "Skipping malformed external dialogue entry: %s — %s", entry, e, exc_info=True
                )
                continue

        # Append loaded dialogues to existing set
        if extra_chains:
            self.dialogues = self.dialogues + extra_chains

    def get_dialogue(
        self,
        context: DialogueContext,
        speaker_name: str,
        speaker_milano: dict[str, int],
        speaker_traits: list[str],
        convivenza: ConvivenzaLevel,
    ) -> DialogueOption | None:
        """
        Get the best matching dialogue for current context.

        Returns:
            DialogueOption if match found, None otherwise.
        """

        # Filter dialogues by context
        matching_chains = [chain for chain in self.dialogues if chain.context == context]

        # Get available lines from all chains
        all_available_lines: list[DialogueOption] = []
        for chain in matching_chains:
            # Skip if on cooldown
            cooldown = self.dialogue_cooldown.get(chain.dialogue_id, 0)
            if cooldown > 0:
                continue

            lines = chain.get_available_lines(speaker_milano, speaker_traits, convivenza, context)
            all_available_lines.extend(lines)

        if not all_available_lines:
            return None

        # Return first available (can add priority logic later)
        return all_available_lines[0]

    def update_cooldowns(self, delta_ticks: int = 1) -> None:
        """Decrease cooldowns for all dialogues."""
        for dialogue_id in list(self.dialogue_cooldown.keys()):
            self.dialogue_cooldown[dialogue_id] -= delta_ticks
            if self.dialogue_cooldown[dialogue_id] <= 0:
                del self.dialogue_cooldown[dialogue_id]

    def trigger_dialogue(
        self, dialogue: DialogueOption, dialogue_id: str, cooldown: int = 100
    ) -> None:
        """Trigger a dialogue and set cooldown."""
        self.dialogue_cooldown[dialogue_id] = cooldown

    def update(self, state: object = None, dt: float = 0.0) -> list:
        """Update dialogue system (SystemsRegistry interface). Returns empty intent list."""
        if isinstance(dt, (int, float)):
            self.update_cooldowns(delta_ticks=int(dt))
        return []


# Global instance
dialogue_system = DialogueSystem()
