"""Metodi helper per dialoghi NPC iniziati."""

# Aggiungi questi metodi alla classe Game in main.py


def _check_npc_want_talk(self) -> None:
    """Check se un NPC vicino vuole parlare e apri dialogo."""
    if not hasattr(self, "npc_system"):
        return

    for npc_state in self.npc_system.npc_states:
        if not npc_state.want_to_talk:
            continue

        # Check distanza
        distance = (
            (self.fede.body.centerx - npc_state.x) ** 2
            + (self.fede.body.centery - npc_state.y) ** 2
        ) ** 0.5

        if distance < 150:  # Raggio per dialogo NPC-initiated
            self._open_npc_dialogue(npc_state.character.name)
            npc_state.want_to_talk = False
            break


def _open_npc_dialogue(self, npc_name: str) -> None:
    """Apre un dialogo iniziato dall'NPC con 3 opzioni di risposta."""
    from systems.npc_dialogue import NPCDialogueTone, dialogue_to_choices, get_random_npc_dialogue

    # Determina tono basato su convivenza
    affinity = 50.0  # Default
    if hasattr(self, "social_system"):
        for edge in self.social_system.state.relationships.values():
            if (edge.person_a_name == self.fede.name and edge.person_b_name == npc_name) or (
                edge.person_a_name == npc_name and edge.person_b_name == self.fede.name
            ):
                affinity = edge.affinity_score
                break

    # Map affinity to tone
    if affinity < 25:
        tone = NPCDialogueTone.HOSTILE
    elif affinity < 65:
        tone = NPCDialogueTone.NEUTRAL
    else:
        tone = NPCDialogueTone.FRIENDLY

    # Genera dialogo
    dialogue = get_random_npc_dialogue(npc_name, tone)
    choices = dialogue_to_choices(dialogue)

    # Salva stato dialogo
    self.active_npc_dialogue = {"npc_name": npc_name, "dialogue": dialogue}

    # Mostra dialogo
    self.say(npc_name, [dialogue.opening_line], choices)


def _handle_npc_response(self, npc_name: str, response) -> None:
    """Gestisce la risposta del player a un dialogo NPC."""
    # Aggiorna affinity
    if hasattr(self, "social_system"):
        for edge in self.social_system.state.relationships.values():
            if (edge.person_a_name == self.fede.name and edge.person_b_name == npc_name) or (
                edge.person_a_name == npc_name and edge.person_b_name == self.fede.name
            ):
                edge.affinity_score = max(
                    0, min(100, edge.affinity_score + response.affinity_delta)
                )

                # Ricalcola convivenza level
                from systems.social_system import affinity_to_convivenza

                edge.convivenza = affinity_to_convivenza(edge.affinity_score)
                break

    # Aggiorna frustrazione player
    self.fede.needs.frustrazione = max(
        0, min(100, self.fede.needs.frustrazione + response.frustration_delta)
    )

    # Mostra risposta del player
    self.dialogue.close()
    self.say_fede(response.reply_text, [Choice("Ok", "CLOSE")])
