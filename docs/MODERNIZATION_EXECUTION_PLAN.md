# CONVIVIO - Piano di modernizzazione (esecuzione completa)

Questo documento e' operativo: non descrive solo idee, ma l'ordine reale di lavoro.
L'obiettivo e' avere codice moderno, organizzato, stabile e con feature realmente giocabili.

## Principi guida

- Gameplay prima di tutto: nessuna feature "finta" o non raggiungibile.
- Refactor incrementale: piccoli blocchi testati, senza riscritture pericolose.
- Compatibilita': dove serve, supporto temporaneo legacy + percorso canonico.
- Qualita' continua: test regressivi ad ogni blocco.

## Stato attuale (gia' completato)

- [x] CookingSystem istanziato e registrato nel GameEngine.
- [x] Fix runtime in `FRIDGE_MENU_STORE` (variabile menu corretta).
- [x] EventsSystem allineato agli intent canonici con alias legacy.
- [x] Test intent events aggiunti e verdi.
- [x] Refactor iniziale del dispatcher in `main.py`:
  - [x] estrazione `_resolve_phone_and_lottery_actions`
  - [x] estrazione `_resolve_media_actions`
  - [x] estrazione `_resolve_item_and_context_actions`
  - [x] estrazione `_resolve_hygiene_actions`
  - [x] estrazione `_resolve_rest_and_sleep_actions`
  - [x] estrazione `_resolve_phone_persistence_actions`

## TODO esecutivo completo (ordine a rischio controllato)

Legenda:

- [x] completato
- [~] in corso
- [ ] pianificato

1. [x] Stabilizzare gameplay critico (bug bloccanti, wiring sistemi, intent compat).
2. [x] Estrarre resolver a basso rischio dal mega-dispatcher (`phone`, `media`, `item/context`).
3. [x] Estrarre resolver di stato personale (`hygiene`, `rest/sleep`, `phone persistence`).
4. [x] Estrarre dominio cucina/frigo in resolver dedicato, in sotto-step testati.
5. [x] Coprire il dispatch con test smoke mirati sui resolver principali.
6. [x] Ridurre duplicazioni action/intents e centralizzare alias in un solo punto.
7. [x] Mappare progressivamente le azioni legacy a `IntentType` canonici.
8. [x] Completare/disattivare placeholder non user-facing (TODO/pass in percorsi non giocabili).
9. [x] Hardening edge-case (input `None`, indici invalidi, stati incoerenti).
10. [x] Rifinire documentazione tecnica essenziale per manutenzione futura.
11. [x] Eseguire regressione finale completa e congelare baseline.

## Roadmap esecutiva (prossime implementazioni)

### Fase 5 - Hardening processo (priorita' assoluta prima di feature corpose)

- [~] Consolidare i workflow CI ridondanti in un solo quality gate canonico.
- [~] Allineare toolchain locale e CI (`ruff`, `mypy`, `pytest`) con comandi unificati.
- [~] Introdurre script locali one-shot per validazione completa (Windows/Linux).
- [ ] Eseguire baseline completa post-hardening e congelare risultato.
- [ ] Solo dopo baseline stabile: avvio implementazione feature corpose (`dormant`, `partial`, altre nuove feature).

Definition of Done Fase 5:

- Un solo percorso CI autorevole per lint/type/test.
- Validazione locale eseguibile con un comando unico.
- Nessuna regressione funzionale sui test correnti.
- Feature corpose abilitate solo su base stabile.

### Fase 1 - Decomposizione del mega-dispatcher

- [x] Estrarre blocco Cooking/Fridge in resolver dedicato.
- [x] Estrarre blocchi Delivery e Outdoor/Misc in resolver dedicati.
- [x] Estrarre blocco Bathroom/Cleaning in resolver dedicato.
- [x] Estrarre blocco Sleep/Rest/Divano in resolver dedicato.
- [x] Introdurre mappa di dispatcher leggibile (azione -> handler) dove possibile.
- [x] Aggiungere test mirati per i resolver piu' critici.

Definition of Done Fase 1:

- `_resolve_action` piu' corto e comprensibile.
- Nessuna regressione su test suite.
- Nessun percorso gameplay perso.

### Fase 2 - Unificazione intent/action

- [x] Mappare le azioni legacy principali a `IntentType` canonici.
- [x] Centralizzare conversioni alias in un solo punto.
- [x] Eliminare duplicazioni tra router intent e if/elif legacy dove sicuro.

Definition of Done Fase 2:

- Una sola fonte di verita' per i nomi intent.
- Riduzione di branch duplicati e ambigui.

### Fase 3 - Pulizia feature non complete

- [ ] Inventario TODO/pass nei percorsi core giocabili.
- [ ] Completare o disattivare chiaramente i placeholder.
- [ ] Verificare che ogni feature visibile al player sia davvero utilizzabile.

Definition of Done Fase 3:

- Nessuna feature "esposta ma non giocabile" nei menu principali.
- Placeholder residui isolati e marcati come non-user-facing.

### Fase 4 - Robustezza e manutenzione

- [ ] Test di regressione aggiuntivi per percorsi menu complessi.
- [ ] Hardening su edge case (data None, index invalidi, stati incoerenti).
- [ ] Aggiornamento documentazione tecnica minima per onboarding rapido.

Definition of Done Fase 4:

- Suite stabile.
- Debug piu' veloce.
- Codice leggibile anche da chi entra dopo.

## Regola operativa

Ogni task viene eseguito in questo ordine:

1. Piccolo refactor/fix.
2. Verifica errori statici rilevanti del blocco toccato.
3. Test regressivi.
4. Aggiornamento stato in questo file.

In questo modo lavori creativi e sviluppo tecnico restano allineati senza chiederti di programmare.

## Checkpoint esecuzione (14-03-2026)

- [x] Estratti resolver aggiuntivi: `hygiene`, `rest/sleep`, `phone persistence`.
- [x] Completata estrazione `cooking/fridge` (`_resolve_cooking_core_actions`, `_resolve_cooking_fridge_actions`).
- [x] Estratti anche `delivery/storage` e `outdoor/misc` (`_resolve_delivery_storage_actions`, `_resolve_outdoor_misc_actions`).
- [x] `_resolve_action` convertito a chain ordinata di resolver (mappa di dispatch leggibile).
- [x] Aggiunti test smoke dispatcher (`tests/test_action_dispatch_smoke.py`).
- [x] Estesa smoke coverage su short-circuit finale (`outdoor/misc`).
- [x] Centralizzata normalizzazione alias intent in `models.intents.intent_aliases` (riuso in `EventsSystem`).
- [x] Aggiunti test compatibilita' legacy per dispatch eventi/lotteria.
- [x] Aggiunta compatibilita' action alias nel dispatcher (`LOTTERY_BUY_TICKET`, `LOTTERY_VIEW_STATS`, `NEWS_SHOW_MENU`).
- [x] Estesa compatibilita' action alias (`LOTTERY_SHOW_MENU`, `LOTTERY_CHECK_DRAW`, `NEWS_SHOW_SPORTS`, `NEWS_SHOW_GENERAL`).
- [x] Aggiunti test routing alias action (`tests/test_action_alias_compat.py`).
- [x] Centralizzato helper action alias (`models.intents.action_aliases`) e riuso nel dispatcher.
- [x] Aggiunti test helper alias action (`tests/test_action_aliases_helper.py`).
- [x] Estesi alias centralizzati anche ai flussi TV (`TV_WATCH_LOTTO`, `TV_WATCH_AFFARI_TUOI`, `TV_WATCH_NEWS`).
- [x] Estesa anche la coverage del helper alias per il gruppo TV.
- [x] Allineati anche alias canonici delivery/spesa (`DELIVERY_ORDER`, `DELIVERY_SPESA_START`) con routing legacy.
- [x] Allineati alias canonici cooking sicuri (`COOKING_VIEW_RECIPES`, `COOKING_COOK_RECIPE`, `COOKING_COOK_PAN_ITEM`).
- [x] Normalizzato input action in `_resolve_action` (uppercase) per bridge robusto intent.value -> dispatcher legacy.
- [x] Completati alias phone/menu sicuri (`PHONE_OPEN`/`PHONE_BACK`, `PHONE_CLOSE`/`CLOSE`).
- [x] Completati alias persistence sicuri (`PERSISTENCE_*` -> `PHONE_*`) per saves/scroll.
- [x] Completati alias hygiene/rest sicuri (`NEEDS_BATHROOM` -> `GABINETTO_USE`, `NEEDS_SLEEP` -> `SLEEP`).
- [x] Completato alias interaction sicuro (`INTERACTION_DOOR_EXIT` -> `EXIT_DOOR`) per menu uscita.
- [x] Completati alias house-cleaning sicuri (`HOUSE_CLEAN_TABLE` -> `CLEAN_TABLE`, `HOUSE_CLEAN_WINDOW` -> `WINDOW_CLEAN`).
- [x] Completato alias economy sicuro (`ECONOMY_CHECK_BALANCE` -> `PHONE_BANK`).
- [x] Completato alias interaction delivery sicuro (`INTERACTION_EXAMINE_DELIVERY` -> `VIEW_PENDING`).
- [x] Completati delegate reali in `ui/game_dialogs.py` (rimossi placeholder `pass` per inventario/lotteria/ricette/TV lotto).
- [x] Esplicitati no-op intenzionali in percorsi non user-facing (`systems/social_system.py`, `systems/cooking.py`) con `return None`.
- [x] Hardening payload numerici nel dispatcher (`_parse_int_payload` + guardie nei resolver TV/lotteria/item/hygiene/rest/persistence/cooking).
- [x] Aggiunti test edge-case payload non numerici (`tests/test_action_alias_compat.py`).
- [x] Aggiornata documentazione tecnica intent/alias/dispatch (`docs/INTENT_API.md`).
- [x] Regressione completa eseguita dopo ogni passaggio.
- Risultato ultimo run: `105 passed`.

## Checkpoint esecuzione (15-03-2026)

- [x] Rieseguita validazione master: `python test_final_validation.py` -> `4/4`.
- [x] Rieseguita suite estesa: `python -m pytest -q` -> `106 passed`.
- [x] Scelta strategica confermata: prima hardening manutenibilita'/processo, poi feature corpose.
- [~] Avviato consolidamento operativo Fase 5.
- [x] Centralizzate le TypedDict di `main.py` in `main_types.py` (ridotta duplicazione e accoppiamento).
- [x] Centralizzato helper `parse_int_payload` in `main_types.py` con call-site aggiornati.
- [x] Aggiunti test regressivi dedicati (`tests/test_main_refactor_regression.py`).
- [x] Regressione strict post-refactor: `108 passed`, `ruff` clean, `mypy` clean.
- [x] One-shot hardening su `main.py`: riorganizzazione blocco import/init/logging e normalizzazione stile con fix automatici safe.
- [x] Allineate guardrail stile repository (`.flake8`, `setup.cfg`) per ridurre drift tra ambienti.
- [x] Regressione strict post-hardening one-shot: `108 passed`, final validation `4/4`, `ruff` clean, `mypy` clean.
