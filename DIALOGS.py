# =========================================================
# DIALOGS.py - Tutti i dialoghi del gioco
# =========================================================
# Formato: ogni dialogo è una stringa che può contenere {var} per variabili

DIALOGS = {
    # === DIVANO ===
    "divano_initial": "Mi siedo. Ma il tempo non è gratis",
    "divano_rest_15": "Quindici minuti. Il peso scende. Per un attimo.",
    "divano_rest_60": "Un'ora. La testa fa meno rumore. Poco, ma aiuta.",
    "divano_tv_scroll": "Scrolla. Uno scrolls. Due. Tre. Infiniti",
    # === LETTO ===
    "letto_sleep_8h": "Otto ore. Mi sento quasi umana. Quasi.",
    "letto_sleep_4h": "Quattro ore. Non è niente, ma è qualcosa.",
    "letto_sleep_1h": "Un'ora. Un respiro. Quando torno a stare qui, sappi che è colpa tua.",
    "letto_cannot_sleep": "Mi giro e mi rigiro. Non parte",
    # === GABINETTO ===
    "gabinetto_intro": "Mi serve. {urgency}",
    "gabinetto_pipi": "Pipì",
    "gabinetto_cacca": "Cacca",
    "gabinetto_scroll": "Scrolla i social",
    # === FRIGO ===
    "frigo_open": "Apri il frigo. Scegli.",
    "frigo_empty": "Ok. È vuoto davvero",
    "frigo_hungry": "Muoio di fame. Ho bisogno di mangiare ora.",
    # === DISPENSA ===
    "dispensa_open": "Luogo fresco e asciutto. Scegli.",
    # === CUCINA ===
    "cucina_intro": "Qui cucino. Se ho gli ingredienti...",
    "cucina_no_recipes": "Non so cucinare niente ancora...",
    "cucina_recipe_intro": "Come faccio {recipe}?",
    "cucina_selecting_ingredients": "Scelgo gli ingredienti...",
    "eureka_recipe": "Aspetta! Ho scoperto {recipe}!",
    "recipe_learned_news": "Oh! Ho visto la ricetta di {recipe}! Devo ricordarla.",
    # === DOCCIA ===
    "doccia_intro": "Una doccia. {urgency}",
    "doccia_critical": "Sono sporchissima. Mi fa schifo stare così.",
    # === TAVOLO ===
    "tavolo_clean": "Il tavolo è pulito. Raro",
    "tavolo_dirty_level_1": "Il tavolo ha qualche macchia",
    "tavolo_dirty_level_2": "Ci sono piatti ovunque",
    "tavolo_dirty_level_3": "Il tavolo è incrostato. Non è più sporco: è un messaggio",
    "tavolo_collect_plates": "Ritiro i piatti",
    # === FINESTRA ===
    "finestra_look": "Guardo fuori",
    "finestra_dirty": "La finestra è sporca. Mi fa venire voglia di non guardare più fuori",
    "finestra_night": "È una di quelle notti che ti cambiano l'umore senza chiedere permesso",
    "finestra_wind_strong": "Il vento continua fortissimo e onestamente ho paura",
    "finestra_wind_insecure": "Non mi sento in sicurezza",
    "finestra_wind_sound": "Lo sento attraverso le tapparelle e i vetri della finestra",
    "finestra_wind_loud": "Fa un rumore invasivo, fuori dal comune per essere un vento normale",
    "finestra_wind_passes": "Non passa",
    # === PORTA ===
    "porta_intro": "La maniglia è fredda. Fuori c'è il quartiere. Non ancora",
    "porta_outside": "Il quartiere arriverà. Ora no",
    "porta_rider_here": "Il rider aspetta con {item}. Decido adesso: mangio o rimando?",
    "porta_rider_leaves": "Il rider se ne va.",
    "porta_empty_package": "Solo carta. Un vuoto apposta",
    "porta_torn_label": "Etichetta strappata. Non è un errore",
    "porta_deliver_ring": "Driiin. È arrivato il rider.",
    "porta_missed_delivery": "Me lo sono perso. Perfetto",
    # === DELIVERY & SHOPPING ===
    "delivery_penalty": "Mi hanno addebitato {amount}€ per la consegna persa. Che giornata.",
    "delivery_no_money_penalty": "Non ho abbastanza soldi per la penale della consegna. Problema in sospeso.",
    "delivery_late_wakeup": "Mi sono svegliata tardi. Il sacchetto no",
    "order_food": "Ordino {food}",
    # === SPESA ORGANIZZAZIONE ===
    "spesa_organize": "Dove metto {item}?",
    "spesa_hint_fridge": "(Questo dovrebbe stare al freddo...)",
    "spesa_hint_pantry": "(Questo preferisce un luogo fresco e asciutto...)",
    # === TV ===
    "tv_intro": "Accendo la TV. Forse trovo qualcosa di interessante.",
    "tv_watch": "Stacco la testa per un'ora. Almeno una cosa che funziona.",
    # === SMARTPHONE ===
    "phone_order": "Ordino {food}",
    "phone_scroll_1": "Scrolla. Feed infinito.",
    "phone_scroll_2": "Uno scrolls. Due. Tre. Infiniti",
    "phone_save_success": "Salvato in slot {slot}",
    "phone_save_error": "Errore nel salvataggio",
    "phone_overwrite_success": "Sovrascritto slot {slot}",
    "phone_load_success": "Caricato slot {slot}",
    "phone_load_error": "Errore nel caricamento",
    # === BANCA ===
    "banca_rent_paid": "Pagato l'affitto di {amount}€. Provo a fare la brava.",
    "banca_rent_unpaid": "Non ho i soldi per l'affitto questo mese. Devo gestire le conseguenze.",
    "banca_money_found_5": "Cinque euro. Cinquecento indietro. Milano ogni tanto sbaglia",
    "banca_money_found_50": "Cinquanta. Non cambia niente. Però respira",
    "banca_no_money_found": "Niente. Come previsto",
    # === LOTTERIA ===
    "lottery_win": "VINTO!",
    "lottery_draw": "Estrazione lotteria",
    # === NOTIZIE / NEWS ===
    "news_intro": "Notizie. Feed. Mondo.",
    # === GRUPPO CASA ===
    "gruppo_casa_message": "Scrivo: 'Raga, il tavolo/piatti'.",
    # === CRITICA ===
    "critical_hunger": "Muoio di fame. Ho bisogno di mangiare ora.",
    "critical_sleep": "Non riesco a stare sveglia. Devo dormire adesso.",
    "critical_hygiene": "Sono sporchissima. Mi fa schifo stare così.",
    "critical_bathroom": "Ok, adesso no. Adesso subito",
    "critical_ruins": "È incredibile quanto velocemente mi rovino da sola",
}
