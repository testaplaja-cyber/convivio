# README Sistema Relazioni

Questo documento descrive lo stato attuale del sistema relazionale NPC/player.

## Panoramica

Moduli principali:
- `systems/social_system.py`
- `systems/social_menu.py`
- `systems/dialogue_system.py`
- `systems/social_ui.py`
- `main.py`

Il sistema copre:
- Affinita' tra personaggi
- Livelli di convivenza
- Stress sociale globale (densita')
- Mood temporanei
- Azioni sociali (menu dedicato)

## Convivenza: livelli e soglie

Enum `ConvivenzaLevel` in `systems/social_system.py`:
- `BELLIGERANT` (0-9)
- `UNCIVIL` (10-24)
- `QUESTIONABLE` (25-44)
- `CIVIL` (45-64)
- `PLEASANT` (65-84)
- `BROTHERHOOD` (85-100)

Funzione di mapping:
- `convivenza_from_score(score)`

## Strutture dati principali

### SocialEdge
Relazione direzionale `person_a -> person_b` con:
- `affinity_score` (0-100)
- `learning_influence` (-1..+1)
- `faction_name`
- contatori: `interaction_count`, `conflict_count`, `cooperation_count`

### SocialState
Stato sociale globale:
- `relationships`: mappa relazioni
- `factions`: mappa fazioni
- `moods`: stati umore temporanei
- `density_ratio`
- `global_frustration_modifier`
- `house_conflict_level`

### Mood
Enum `MoodType`:
- `NEUTRAL`
- `IRRITATO`
- `SODDISFATTO`
- `IN_ANSIA`

`MoodState` ha TTL in minuti.

## Meccaniche attive nel sistema

### Relazioni base
- Creazione/inizializzazione relazioni
- Lettura relazione tra due personaggi
- Modifica affinity con clamp 0..100

### Stress sociale globale
- `calculate_global_stress(num_people, num_rooms)`
- Aumenta `global_frustration_modifier` quando densita' > 1.5

### Conflitto casa
- `calculate_conflict_level()` derivato dai livelli convivenza
- usato anche in HUD sociale compatto

### Mood flags automatici
- `_update_mood_flags()` imposta mood in base al livello convivenza

## Fazioni e influenza (presenti ma avanzate)

Sono presenti API per:
- verifica formazione fazione (`can_form_faction`)
- influenza da apprendimento (`apply_learning_influence`)
- influenza da rifiuto (`apply_rejection_influence`)

Nota: sono funzionalita' esistenti ma con integrazione gameplay ancora parziale rispetto al core.

## Menu Azioni Sociali (`systems/social_menu.py`)

Azioni disponibili:
- `GREET`
- `SMALL_TALK`
- `ASK_HELP`
- `COMPLIMENT`
- `DEEP_TALK`
- `SHARE_MEAL`
- `INVITE_FACTION`
- `SHARE_RESOURCES`

Ogni azione definisce:
- livello minimo convivenza
- delta affinity
- delta frustrazione
- eventuali requisiti statistici

## Integrazione nel gioco

Integrazione attiva osservabile:
- update sociale nel loop (`main.py`)
- uso affinity/convivenza nei dialoghi NPC
- visualizzazione relazioni e conflitto in HUD/menu
- modifiche affinity da eventi sociali specifici (es. conflitti/furti)

Integrazione ancora da approfondire:
- ciclo completo fazioni gameplay-driven
- peso strutturale dei mood nel decision making NPC
- uso esteso dei contatori interazione/cooperazione/conflitto

## Decisioni condivise V0.3 (2026-03-15)

Queste regole sono state concordate per la prossima implementazione.

1. Relazione forte = amicizia costruita da dialoghi ed esperienze condivise.
2. Target sociale principale: coinquilini.
3. Meccanica del punto 6 (discussione design precedente) disabilitata, salvo casi/eventi speciali.
4. Entita' non sempre presente: appare casualmente per 2-3 giorni e poi scompare.
5. Sistema possesso/consumo sostanze collegato alla rubrica contatti (Carlino, Bubu).
6. Ruoli fornitura: Carlino vende alcol, Bubu vende altre sostanze.
7. Pulizia: ciclo collettivo settimanale con un coinquilino delegato ogni settimana.
8. Sporcizia ambientale estesa: ogni oggetto puo' sporcarsi, pavimento incluso.
9. Regola uniformita' dove indicato: uguale per tutti.
10. Riparazioni: quando qualcosa si rompe, NPC incaricato ripara in un tempo variabile in base al tipo di guasto.
11. Punto 14 marcato come "da definire" in un passaggio successivo.
12. Quiz calcio confermato come primo tema, con possibile estensione a quiz generici che influenzano i tratti in creazione personaggio.

## File di riferimento principali

- `systems/social_system.py`
- `systems/social_menu.py`
- `systems/dialogue_system.py`
- `systems/social_ui.py`
- `main.py`
- `tests/test_social_system.py`
