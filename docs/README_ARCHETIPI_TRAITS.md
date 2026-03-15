# README Archetipi e Tratti

Questo documento riassume lo stato attuale del sistema tratti/archetipi presente nel codice.

## Panoramica

Il sistema vive principalmente in:
- `models/archetypes.py`
- `models/trait_effects.py`
- `models/traits_loader.py`
- `models/character.py`
- `models/meta.py`

Componenti principali:
- `TRAITS_MAP`: dizionario completo dei tratti con modificatori.
- `TRAITS`: wrapper compatibile (lista + mapping) per legacy code.
- `ARCHETYPES`: 20 archetipi emergenti.
- `compute_archetype(traits_list, milano_dict)`: calcolo archetipo da tratti + MILANO.

## Tratti Attualmente Definiti

### Tratti fisici (3)
1. Vescica Debole
2. Metabolismo Rapido
3. Insonne

### Tratti comportamentali (29)
1. Meticoloso
2. Disordinato
3. Rumoroso
4. Gourmet
5. Occupatore Seriale
6. Germofobico
7. Emotiva
8. Passivo-Aggressiva
9. Pacifista
10. Loner
11. Socievole
12. Responsabile
13. Ipocondriaca
14. Salutista
15. Minimalist
16. Ribelle
17. Indipendente
18. Creativa
19. Affettuosa
20. Parassita
21. Tossica
22. Sensibile al Rumore
23. Manipolatore
24. Opportunista
25. Intollerante
26. Avventuriero
27. Dipendente Tech
28. Atletico
29. Ottimista
30. Pessimista
31. Pigro
32. Ambiziosa

Nota: il codice dichiara 32 tratti totali (3 fisici + 29 comportamentali).

## Struttura di un tratto

Ogni tratto in `TRAITS_MAP` contiene:
- `category`: `fisica` o `comportamentale`
- `frustration_mult`: moltiplicatore frustrazione
- `needs_decay_mult`: moltiplicatori decadimento bisogni (fame/sonno/igiene/bagno)
- `action_duration_mult`: moltiplicatore durata azioni
- `effects`: effetti speciali (es. `noise_generation`, `cleaning_priority`, `cooking_quality_bonus`, ecc.)

## Effetti supportati (trait_effects)

Da `models/trait_effects.py`:
- `get_trait_effects(traits, effect_key)`
- `get_needs_decay_mult(traits, need_name)`
- `get_frustration_mult(traits)`
- `get_action_duration_mult(traits)`

Nel file e' presente anche `AVAILABLE_EFFECTS` con il catalogo effetti riconosciuti.

## Archetipi Attualmente Definiti (20)

1. L'Ombra
2. Il Motore
3. L'Edonista
4. Il Parassita
5. Il Mediatore
6. Il Territoriale
7. Il Catalizzatore
8. Il Vampiro Sociale
9. Il Sognatore
10. Il Pragmatico
11. Il Monaco
12. Il Tecnofilo
13. La Leader
14. Il Sabotatore
15. L'Artista
16. Il Guaritore
17. Il Ladro
18. Il Profeta
19. Il Recluso
20. L'Imprenditore

## Struttura di un archetipo

Ogni archetipo in `ARCHETYPES` include:
- `keys`: tratti chiave
- `milano`: vincoli MILANO (es. `>=7`, `<4`)
- `sum_threshold`: soglia di supporto
- `effects`: moltiplicatori/bonus archetipo
- `compat`: tratti compatibili
- `incompat`: tratti incompatibili

## Calcolo archetipo

`compute_archetype()` usa uno score per ciascun archetipo:
- match tratti chiave (peso alto)
- verifica condizioni MILANO
- confronto finale del punteggio

Viene usato in:
- `models/character.py` (personaggio player)
- `models/meta.py` (protagonisti/roommates)
- `models/traits_loader.py` (fallback e caricamento da dati)

## Integrazione attuale nel gameplay

In base al codice attuale:
- Tratti: integrati su frustrazione, cooking, durate azioni, alcuni comportamenti sociali.
- Archetipi: calcolati e presenti, usati in parte (compatibilita', UI, gating dialoghi).
- MILANO: usato come base per gating e logiche selettive, ma non ancora pienamente omnipresente.

## Decisioni condivise V0.3 (2026-03-15)

Queste regole sono state concordate per la prossima implementazione.

1. Stesso sistema tratti/abilita' per player e personaggi generati.
2. Le abilita' sociali influenzano sia il dialogo sia la crescita relazione.
3. Creazione personaggio con budget massimo di bonus assegnabili (equilibrio build).
4. Compatibilita' usata in modalita' base.
5. Le app di dating entrano tra i driver comportamentali: un personaggio con dipendenza le usa piu' spesso per autoregolazione emotiva.
6. Possibile quiz in creazione personaggio (es. tema calcio) per orientare/rafforzare tratti; da finalizzare in una fase successiva.

## File di riferimento principali

- `models/archetypes.py`
- `models/trait_effects.py`
- `models/traits_loader.py`
- `models/character.py`
- `models/meta.py`
- `systems/dialogue_system.py`
- `systems/npc.py`
- `systems/social_ui.py`
