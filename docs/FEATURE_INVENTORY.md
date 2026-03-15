# CONVIVIO Feature Inventory

Inventario operativo delle feature presenti nel codice di gioco al 2026-03-15.

Obiettivo di questo file:
- elencare tutte le feature e i sistemi emersi dal codice;
- distinguere cosa e' realmente gameplay-wired da cio' che e' solo parzialmente integrato;
- avere una base pratica per decidere cosa tenere, congelare o rifare.

Legenda stato:
- `Wired`: usato nel loop o nelle UI principali del gioco.
- `Secondary`: presente e utilizzabile, ma non centrale al loop core.
- `Partial`: esiste nel codice ma con integrazione limitata, incompleta o debole.
- `Dormant`: quasi solo scaffolding/modello, con pochi o nessun aggancio chiaro al gameplay reale.

## 1. Core Gameplay

### 1.1 Loop, tempo e stato base
- `Wired` Ciclo temporale giorno/orario con minuti di gioco e giorni della settimana.
  File principali: `core/game_engine.py`, `models/game_state.py`, `main.py`
- `Wired` Stato runtime del gioco: dialoghi attivi, timer, popup queue, elapsed time, stato pause.
  File principali: `core/game_engine.py`, `models/game_events.py`, `main.py`
- `Wired` Selezione livello e caricamento di protagonista/coinquilini in base al livello.
  File principali: `models/meta.py`, `core/game_engine.py`, `main.py`

### 1.2 Movimento e spazio di gioco
- `Wired` Movimento player con collisioni contro oggetti e NPC.
  File principali: `main.py`, `core/game_engine.py`, `systems/npc.py`
- `Wired` Stanza unica runtime con layout hardcoded e oggetti interagibili.
  Oggetti principali: frigo, dispensa, piano cottura, doccia, gabinetto, lavandino, letto, finestra, tv, divano, tavolo, borsa, porta.
  File principali: `core/game_engine.py`, `main.py`
- `Partial` Sistema multi-room con room graph, uscite e layout per livello.
  Esiste, ma non governa ancora il runtime principale.
  File principali: `models/room.py`

### 1.3 Player character
- `Wired` Personaggio principale con identita', job, regione, squadra, tratti, archetipo, stats MILANO e needs.
  File principali: `models/character.py`, `core/game_engine.py`, `models/meta.py`
- `Wired` Inventario del player e world items.
  File principali: `models/character.py`, `core/game_engine.py`, `main.py`
- `Wired` Animazione base del player, facing e bobbing.
  File principali: `game/animation.py`, `models/character.py`, `main.py`

## 2. Needs, Casa, Cibo e Sopravvivenza

### 2.1 Needs e frustrazione
- `Wired` Sistema bisogni del player: fame, sonno, igiene, bagno.
  File principali: `systems/needs.py`, `models/character.py`, `models/game_state.py`
- `Wired` Frustrazione/insoddisfazione come stat centrale generata da bisogni, disordine, eventi e contesto sociale.
  File principali: `systems/needs.py`, `systems/house.py`, `main.py`
- `Wired` Popup e spikes quando i bisogni entrano in zona critica.
  File principali: `systems/needs.py`, `main.py`

### 2.2 Casa e pulizia
- `Wired` Tavolo sporco/incrostato con accumulo di sporco e frustrazione passiva.
  File principali: `systems/house.py`, `models/game_state.py`, `main.py`
- `Wired` Sporcizia finestra e stato generale della casa.
  File principali: `systems/house.py`, `models/game_state.py`
- `Secondary` Mini-loop di pulizia/ordine come parte del mantenimento casa.
  File principali: `main.py`, `systems/house.py`

### 2.3 Frigo, dispensa e storage
- `Wired` Fridge state e pantry state con contenuti persistenti.
  File principali: `models/food.py`, `core/game_engine.py`, `main.py`
- `Wired` Gestione ingredienti in frigo/dispensa, rimessa in frigo dall'inventario, organizzazione spesa.
  File principali: `systems/cooking.py`, `main.py`, `handlers/menu_handler.py`
- `Wired` Carrello spesa per ingredienti e checkout.
  File principali: `handlers/menu_handler.py`, `systems/delivery.py`, `main.py`

### 2.4 Cooking
- `Wired` Ricette, verifica ingredienti, consumo ingredienti, cottura, qualita', burn/ready timing.
  File principali: `systems/cooking.py`, `models/food.py`, `data_food.py`, `main.py`
- `Wired` Cibi cucinati, qualita', temperatura, sollievo dai bisogni e penalita' da qualita' bassa.
  File principali: `systems/cooking.py`, `models/food.py`
- `Wired` Scoperta ricette e gestione ingredienti selezionati.
  File principali: `systems/cooking.py`, `main.py`

## 3. Delivery, Spesa e Furti

### 3.1 Delivery player
- `Wired` Ordini da telefono con menu asporto e menu "Altro".
  File principali: `handlers/menu_handler.py`, `systems/delivery.py`, `main.py`
- `Wired` Delivery con owner, ETA, arrivo, pickup, timeout e perdita ordine.
  File principali: `systems/delivery.py`, `models/game_events.py`, `main.py`
- `Wired` Progressione delivery legata al game clock.
  File principali: `systems/delivery.py`, `main.py`, `tests/test_delivery_game_clock_progression.py`

### 3.2 Spesa a domicilio
- `Wired` Ordine spesa con carrello ingredienti, consegna e organizzazione item.
  File principali: `handlers/menu_handler.py`, `systems/delivery.py`, `main.py`
- `Wired` Ritiro spesa e smistamento item verso storage corretto.
  File principali: `systems/cooking.py`, `main.py`

### 3.3 Delivery/NPC theft
- `Wired` Pending deliveries per coinquilini e person_spesa per proprietario.
  File principali: `systems/delivery.py`, `main.py`
- `Wired` Furto da pending delivery o spesa dei coinquilini.
  File principali: `main.py`, `handlers/menu_handler.py`
- `Wired` NPC opportunisti che possono tentare furti in base a tratti/stats.
  File principali: `systems/npc.py`, `main.py`

## 4. NPC e Social Gameplay

### 4.1 NPC base
- `Wired` Spawn, rendering, movimento idle, collisioni, facing e animazione degli NPC.
  File principali: `systems/npc.py`, `core/game_engine.py`
- `Wired` NPC wants-to-talk con trigger per prossimita'.
  File principali: `systems/npc.py`, `main.py`
- `Wired` NPC action loop base guidato da bisogni semplici: mangiare, dormire, bagno, doccia, order delivery, order spesa.
  File principali: `systems/npc.py`
- `Partial` AI NPC coerente su bisogni profondi, occupazione stanze e routing tra room multiple.
  File principali: `systems/npc.py`, `models/room.py`

### 4.2 Relazioni base
- `Wired` Affinity score tra player e NPC.
  File principali: `systems/social_system.py`, `main.py`
- `Wired` Convivenza levels derivati dall'affinity score.
  File principali: `systems/social_system.py`, `main.py`
- `Wired` Menu relazioni / convivenza e HUD sociale compatto.
  File principali: `main.py`, `systems/social_ui.py`, `ui/social_ui.py`
- `Wired` Penalita' sociali da furto/scoperta e modifiche di affinity.
  File principali: `main.py`, `systems/social_system.py`

### 4.3 Social avanzato
- `Partial` Mood states temporanei nel social system.
  File principali: `systems/social_system.py`
- `Partial` House conflict level calcolato e mostrato nell'HUD.
  File principali: `systems/social_system.py`, `systems/social_ui.py`, `main.py`
- `Partial` Factions, learning influence, rejection influence, cooperation/conflict counters.
  La struttura esiste ma l'uso nel gameplay reale e' limitato.
  File principali: `systems/social_system.py`, `systems/dialogue_system.py`

### 4.4 Dialogue system
- `Wired` Dialoghi NPC con gating per MILANO, traits e convivenza.
  File principali: `systems/dialogue_system.py`, `main.py`, `data/dialogues_social.json`
- `Wired` Risposte del player con delta su affinity e frustrazione.
  File principali: `main.py`, `systems/npc_dialogue.py`
- `Partial` Contesti dialogo avanzati come faction offer e combinazioni archetipali piu' profonde.
  File principali: `systems/dialogue_system.py`

### 4.5 Social actions
- `Secondary` Menu di azioni sociali con greeting, small talk, ask help, deep talk, share meal, faction/share resources.
  Presenti come sistema dedicato, ma non paiono centrali nel loop attuale quanto i dialoghi base.
  File principali: `systems/social_menu.py`

## 5. Personalita', Stats e Meta-sistemi Personaggio

### 5.1 MILANO
- `Wired` Sei stats MILANO: M, I, L, A, N, O.
  File principali: `models/character.py`, `models/meta.py`, `core/game_engine.py`
- `Secondary` Schermata/visualizzazione stats personaggio.
  File principali: `main.py`
- `Partial` Uso profondo e diffuso delle stats in tutto il gameplay.
  Oggi sono usate in dialoghi, alcuni check ed eventi, ma meno di quanto prometta il sistema.
  File principali: `main.py`, `systems/dialogue_system.py`, `systems/events_system_extended.py`, `systems/health.py`

### 5.2 Traits
- `Wired` Sistema traits caricati da dati canonici.
  File principali: `models/traits_loader.py`, `models/character.py`, `models/meta.py`
- `Wired` Effetti traits su frustrazione, cooking, action duration, sporcizia e altri modifier.
  File principali: `models/trait_effects.py`, `systems/cooking.py`, `systems/house.py`

### 5.3 Archetypes
- `Wired` Calcolo automatico archetipo da traits + MILANO.
  File principali: `models/archetypes.py`, `models/character.py`, `models/meta.py`
- `Secondary` Compatibilita' iniziale tra NPC e player basata su archetipi/traits.
  File principali: `systems/npc.py`, `models/archetypes.py`
- `Partial` Uso degli archetipi come vero layer gameplay autonomo.
  Oggi contano soprattutto per UI, compatibilita' e parte dei dialoghi.
  File principali: `systems/social_ui.py`, `systems/dialogue_system.py`, `main.py`

## 6. Economia, Giochi e Sistemi Laterali

### 6.1 Banca ed economia
- `Wired` Saldo banca, spese, storici movimenti, addebiti e accrediti.
  File principali: `models/game_state.py`, `handlers/menu_handler.py`, `main.py`
- `Partial` Rent state e progressione economica piu' ampia.
  File principali: `models/game_state.py`

### 6.2 Lotteria
- `Wired` Sistema lotteria con acquisto rapido ticket, selezione numeri, draw schedule e statistiche.
  File principali: `handlers/lottery_handler.py`, `systems/lottery.py`, `systems/lottery_intent_system.py`, `ui/lottery.py`, `main.py`
- `Wired` Auto-giocata NPC in contesti specifici e quick ticket.
  File principali: `systems/npc.py`, `main.py`

### 6.3 News
- `Wired` Sistema notizie generali e sportive con mood effect.
  File principali: `systems/news.py`, `handlers/news_handler.py`, `main.py`
- `Wired` Viewer notizie dal telefono e filtri per categoria.
  File principali: `handlers/news_handler.py`, `main.py`

### 6.4 Affari Tuoi
- `Secondary` Mini-sistema TV Affari Tuoi con bonus/malus umorale e calendario fascia oraria.
  File principali: `systems/affari_tuoi.py`, `main.py`

### 6.5 Gym
- `Secondary` Sistema palestra con membership, attivita', visite e benefici/malus.
  File principali: `models/gym.py`, `main.py`

## 7. Salute, Malattie, Ospedale e Farmacia

### 7.1 Health system
- `Wired` Sistema malattie con severita', durata, progressione e disease effects.
  File principali: `systems/health.py`, `models/npc_health.py`, `main.py`
- `Wired` Active diseases e modificatori ai bisogni del player.
  File principali: `systems/health.py`, `systems/needs.py`
- `Partial` Coinvolgimento pieno della salute nei loop di scelta del gameplay quotidiano.
  File principali: `systems/health.py`, `main.py`

### 7.2 Hospital
- `Dormant` Ospedale con ricoveri, costi giornalieri, dimissioni e ICU/clinic/hospital levels.
  Il sistema e' implementato ma con pochi agganci evidenti al gameplay reale.
  File principali: `models/hospital.py`, `core/game_engine.py`

### 7.3 Pharmacy
- `Dormant` Farmacia/medicine model per classi di medicinali ed effetti associati.
  Presenza strutturale chiara, integrazione runtime non centrale.
  File principali: `models/pharmacy.py`

## 8. Eventi e Contenuti Dinamici

### 8.1 Events base
- `Wired` Sistema eventi base registrato nei systems e instradato via intent/update loop.
  File principali: `systems/events.py`, `core/game_engine.py`, `core/intent_router.py`

### 8.2 Extended stats-gated events
- `Partial` Sistema eventi avanzati guidati da MILANO, tratti, frustrazione e orario.
  Molto ricco sul piano dati/logica, ma non risulta integrato con la stessa solidita' del resto del loop.
  File principali: `systems/events_system_extended.py`, `main.py`, `core/game_engine.py`

### 8.3 Rare flags e contenuti contestuali
- `Wired` Rare flags / one-shot tracking per evitare ripetizioni e segnali unici.
  File principali: `models/food.py`, `core/game_engine.py`, `systems/needs.py`, `main.py`

## 9. UI, Menu e Navigazione

### 9.1 UI base
- `Wired` Dialogue UI, popup queue, fade, pause UI, tooltip, context menu.
  File principali: `ui/dialogue_ui.py`, `ui/context_ui.py`, `ui/pause_ui.py`, `ui/ui_helpers.py`, `main.py`
- `Wired` Phone UI e phone controller/menu system.
  File principali: `ui/phone.py`, `ui/phone_controller.py`, `handlers/menu_handler.py`, `main.py`

### 9.2 Menus contenutistici
- `Wired` Menus per banca, notizie, lotteria, ordini, spesa, inventario, save/load.
  File principali: `handlers/menu_handler.py`, `handlers/news_handler.py`, `handlers/lottery_handler.py`, `main.py`

## 10. Persistence

### 10.1 Save/Load
- `Wired` Salvataggio e caricamento di stato di gioco esteso.
  Include needs, banca, lotteria, storage cibo, ricette imparate, weather, rare flags, delivery, ecc.
  File principali: `main_persistence.py`, `game/persistence.py`, `save_manager.py`, `main.py`
- `Wired` Save slots con metadata e menu dedicati.
  File principali: `handlers/menu_handler.py`, `models/utils.py`, `main.py`

## 11. Feature Inventory Rapido per Decisioni di Refactor

### Tenere sicuramente nel core attuale
- tempo e day cycle
- player movement e object interaction
- needs/frustrazione
- house dirt e storage
- cooking
- delivery/spesa
- banca
- news
- lotteria
- NPC base loop
- dialoghi NPC base
- affinity/convivenza base
- save/load

### Tenere ma trattare come sistemi secondari
- gym
- Affari Tuoi
- social action menu
- social UI compatta

### Candidati forti da congelare temporaneamente
- multi-room runtime reale
- eventi estesi stats-gated
- social avanzato: factions, learning influence, mood system profondo
- hospital
- pharmacy
- uso avanzato di MILANO come layer sistemico globale
- archetypes come layer gameplay autonomo

### Da rifare o rientrodurre meglio in una fase successiva
- AI NPC coerente con bisogni/stanze/risorse condivise
- densita' sociale agganciata a stanze reali
- routing NPC tra room multiple
- malattie/ospedale inseriti in una gameplay loop piu' leggibile
- eventi estesi collegati piu' chiaramente a UI e conseguenze persistenti

## 12. Nota Operativa

Questo file descrive la presenza delle feature nel codice, non una valutazione di qualita'.

Quando una feature e' marcata `Partial` o `Dormant`, significa che:
- esiste davvero nella codebase;
- ma oggi non ha la stessa centralita' o integrazione delle feature `Wired`.

Per il prossimo cleanup conviene usare questo inventario come checklist di pruning temporaneo.

## 13. Riepilogo Finale: Tutti i `Partial` e `Dormant`

### 13.1 Tutti i `Partial`
- Sistema multi-room con room graph e layout per livello (non ancora runtime-driven)
  File principali: `models/room.py`
- AI NPC coerente su bisogni profondi, occupazione stanze e routing multi-room
  File principali: `systems/npc.py`, `models/room.py`
- Social avanzato: mood states temporanei
  File principali: `systems/social_system.py`
- Social avanzato: house conflict level (calcolato e mostrato, ma poco sfruttato come meccanica attiva)
  File principali: `systems/social_system.py`, `systems/social_ui.py`, `main.py`
- Social avanzato: factions, learning influence, rejection influence, cooperation/conflict counters
  File principali: `systems/social_system.py`, `systems/dialogue_system.py`
- Contesti dialogo avanzati (es. faction offer e combinazioni archetipali piu' profonde)
  File principali: `systems/dialogue_system.py`
- Uso profondo e diffuso delle stats MILANO in tutto il gameplay
  File principali: `main.py`, `systems/dialogue_system.py`, `systems/events_system_extended.py`, `systems/health.py`
- Uso degli archetipi come layer gameplay autonomo
  File principali: `systems/social_ui.py`, `systems/dialogue_system.py`, `main.py`
- Rent state e progressione economica piu' ampia
  File principali: `models/game_state.py`
- Coinvolgimento pieno della salute nei loop di scelta quotidiani
  File principali: `systems/health.py`, `main.py`
- Sistema eventi avanzati stats-gated (ricco ma non integrato in modo uniforme col core)
  File principali: `systems/events_system_extended.py`, `main.py`, `core/game_engine.py`

### 13.2 Tutti i `Dormant`
- Ospedale (ricoveri, costi giornalieri, dimissioni, livelli ICU/clinic/hospital) con integrazione gameplay limitata
  File principali: `models/hospital.py`, `core/game_engine.py`
- Farmacia/medicine model (classi di medicinali ed effetti) con integrazione runtime non centrale
  File principali: `models/pharmacy.py`
