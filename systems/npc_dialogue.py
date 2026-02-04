"""Sistema dialoghi iniziati da NPC con opzioni di risposta."""

from dataclasses import dataclass
from enum import Enum

from models.game_events import Choice


class NPCDialogueTone(Enum):
    """Tono del dialogo NPC basato su convivenza."""

    HOSTILE = "hostile"  # Belligerant/Uncivil
    NEUTRAL = "neutral"  # Questionable/Civil
    FRIENDLY = "friendly"  # Pleasant/Brotherhood


@dataclass
class PlayerResponse:
    """Risposta del player a un dialogo NPC."""

    label: str
    affinity_delta: float
    frustration_delta: float
    reply_text: str  # Cosa dice il player


@dataclass
class NPCDialogue:
    """Dialogo iniziato da un NPC con 3 opzioni di risposta."""

    npc_name: str
    opening_line: str  # Cosa dice l'NPC
    tone: NPCDialogueTone
    responses: list[PlayerResponse]  # Sempre 3 opzioni


# Template dialoghi basati su relazione e contesto
def get_random_npc_dialogue(npc_name: str, tone: NPCDialogueTone) -> NPCDialogue:
    """Genera dialogo casuale basato sul tono della relazione."""

    if tone == NPCDialogueTone.HOSTILE:
        return NPCDialogue(
            npc_name=npc_name,
            opening_line=f"{npc_name}: Non ti sopporto più. Che vuoi?",
            tone=tone,
            responses=[
                PlayerResponse(
                    label='😡 "Nemmeno io ti sopporto!"',
                    affinity_delta=-8.0,
                    frustration_delta=5.0,
                    reply_text="Nemmeno io ti sopporto!",
                ),
                PlayerResponse(
                    label='😐 "Lasciamo perdere..."',
                    affinity_delta=0.0,
                    frustration_delta=2.0,
                    reply_text="Lasciamo perdere...",
                ),
                PlayerResponse(
                    label='🙏 "Possiamo provare a parlarci?"',
                    affinity_delta=4.0,
                    frustration_delta=-3.0,
                    reply_text="Possiamo provare a parlarci?",
                ),
            ],
        )

    elif tone == NPCDialogueTone.NEUTRAL:
        return NPCDialogue(
            npc_name=npc_name,
            opening_line=f"{npc_name}: Ehi. Hai un minuto?",
            tone=tone,
            responses=[
                PlayerResponse(
                    label='😊 "Certo, dimmi tutto"',
                    affinity_delta=5.0,
                    frustration_delta=-2.0,
                    reply_text="Certo, dimmi tutto",
                ),
                PlayerResponse(
                    label='😐 "Va bene, veloce però"',
                    affinity_delta=1.0,
                    frustration_delta=0.0,
                    reply_text="Va bene, veloce però",
                ),
                PlayerResponse(
                    label='😒 "Ora no, scusa"',
                    affinity_delta=-3.0,
                    frustration_delta=1.0,
                    reply_text="Ora no, scusa",
                ),
            ],
        )

    else:  # FRIENDLY
        return NPCDialogue(
            npc_name=npc_name,
            opening_line=f"{npc_name}: Ehi! Ti va di fare due chiacchiere?",
            tone=tone,
            responses=[
                PlayerResponse(
                    label='😄 "Volentieri! Come stai?"',
                    affinity_delta=7.0,
                    frustration_delta=-4.0,
                    reply_text="Volentieri! Come stai?",
                ),
                PlayerResponse(
                    label='😊 "Certo, parliamo"',
                    affinity_delta=4.0,
                    frustration_delta=-2.0,
                    reply_text="Certo, parliamo",
                ),
                PlayerResponse(
                    label='😐 "Magari dopo..."',
                    affinity_delta=-2.0,
                    frustration_delta=1.0,
                    reply_text="Magari dopo...",
                ),
            ],
        )


def dialogue_to_choices(dialogue: NPCDialogue) -> list[Choice]:
    """Converte le risposte in Choice objects per il menu."""
    choices = []
    for i, response in enumerate(dialogue.responses):
        choices.append(Choice(response.label, f"NPC_RESPONSE_{i}", response))
    return choices
