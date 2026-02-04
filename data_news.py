# =========================================================
# NEWS DATA - Tutte le notizie del gioco
# =========================================================

# Effetti mood per categoria
MOOD_EFFECTS = {
    "very_positive": -0.04,  # -4% frustrazione
    "positive": -0.02,  # -2% frustrazione
    "neutral": 0.0,  # nessun effetto
    "negative": 0.02,  # +2% frustrazione
    "very_negative": 0.04,  # +4% frustrazione
}

# =========================================================
# NOTIZIE GENERALI
# =========================================================

GENERAL_NEWS = {
    "very_positive": [
        "Scoperta la cura definitiva per ogni forma influenzale.",
        "Energia pulita e gratuita per tutto il pianeta.",
        "Trovato un giacimento d'oro immenso sulla Luna.",
        "L'Onu dichiara ufficialmente la fine della povertà.",
        "Piante del deserto ora producono acqua potabile pura.",
        "Internet satellitare sarà libero e veloce per tutti.",
        "Tutti i debiti mondiali sono stati oggi cancellati.",
        "Gli scienziati hanno raddoppiato l'aspettativa di vita umana.",
        "Invenzione incredibile trasforma la plastica in cibo commestibile.",
        "Pace perpetua firmata tra tutte le nazioni mondiali.",
        "Il cancro è stato sconfitto da un vaccino.",
        "Ogni cittadino riceverà uno stipendio base dallo Stato.",
        "Le api sono tornate a popolare tutto il mondo.",
        "I trasporti pubblici saranno gratuiti in ogni città.",
        "Raggiunta l'immortalità digitale per tutti gli esseri umani.",
    ],
    "positive": [
        "Nuova tecnologia riduce il traffico in ogni metropoli.",
        "Trovato un metodo per pulire tutti gli oceani.",
        "La scuola diventerà un gioco per ogni bambino.",
        "Inaugurata la prima biblioteca sospesa tra le nuvole.",
        "Nasce il primo parco naturale interamente di cioccolato.",
        "Incredibile successo per la prima missione su Marte.",
        "I gatti ora possono comunicare con gli umani.",
        "Tutti i cani abbandonati hanno trovato una casa.",
        "Le tasse scenderanno del cinquanta per cento quest'anno.",
        "Scoperto un nuovo continente ricco di foreste vergini.",
        "Il tempo atmosferico sarà sempre sereno nei weekend.",
        "Ogni casa avrà un robot domestico molto efficiente.",
        "La settimana lavorativa scende a soli tre giorni.",
        "Tornano di moda i valori della vera gentilezza.",
        "Un nuovo filtro solare curerà la pelle invecchiata.",
    ],
    "neutral": [
        "Il colore dell'anno sarà il grigio fumo freddo.",
        "I sassi rotolano verso valle durante la notte.",
        "La conferenza sul vapore si terrà lunedì mattina.",
        "Un nuovo censimento conterà tutte le finestre esistenti.",
    ],
    "negative": [
        "Il prezzo del pane salirà ancora questo mese.",
        "Le ferie estive saranno accorciate per motivi economici.",
        "Un virus informatico ha bloccato molti sportelli bancari.",
        "La pioggia acida rovina i raccolti del sud.",
        "Nuova tassa introdotta sul consumo di aria condizionata.",
        "La batteria degli smartphone durerà solo poche ore.",
        "Il segnale radio disturbato impedisce le chiamate urgenti.",
        "Molti uffici postali chiuderanno durante le ore pomeridiane.",
        "Le zanzare diventeranno resistenti a ogni tipo di spray.",
        "Code interminabili per i vaccini contro la noia.",
        "Il caffè diventerà un bene di lusso raro.",
        "Nuove restrizioni sui viaggi aerei internazionali in arrivo.",
        "Le scarpe nuove inizieranno a cigolare dopo poco.",
        "Molti programmi televisivi sono stati cancellati per protesta.",
        "Il cioccolato fondente sarà presto vietato ai minori.",
        "La posta cartacea impiegherà mesi per essere consegnata.",
        "I parcheggi sotterranei sono tutti attualmente fuori servizio.",
        "Le bollette della luce aumenteranno del venti percento.",
        "Un guasto tecnico ha spento tutti i semafori.",
        "La connessione wifi sarà lenta durante i weekend.",
        "Mancano i pezzi di ricambio per le auto.",
    ],
    "very_negative": [
        "Un asteroide colpirà la Terra tra tre giorni.",
        "L'ossigeno nell'atmosfera sta finendo in modo drastico.",
        "Acqua potabile esaurita in quasi tutto il pianeta.",
        "Il sole smetterà di brillare per un mese.",
        "Guerra totale dichiarata tra le due superpotenze mondiali.",
        "Un terremoto immenso ha distrutto la capitale mondiale.",
        "I computer hanno preso il controllo delle armi.",
        "Tutte le banche hanno perso i risparmi privati.",
        "La gravità terrestre diminuirà improvvisamente del dieci percento.",
        "Invasione aliena confermata dai radar della difesa spaziale.",
        "Un buco nero si sta avvicinando al sistema.",
        "Tutti i raccolti agricoli sono morti per siccità.",
        "La popolazione mondiale resterà senza cibo entro domani.",
        "Gli oceani sono diventati acidi e privi di vita.",
        "Un'eruzione vulcanica globale oscurerà il cielo per anni.",
        "Il denaro cartaceo ha perso ogni valore legale.",
        "Una tempesta solare distruggerà ogni rete elettrica esistente.",
        "Le intelligenze artificiali hanno deciso di ribellarsi oggi.",
        "Inizia l'era glaciale definitiva su tutto il globo.",
        "Ogni forma di comunicazione digitale è stata interrotta.",
    ],
}

# =========================================================
# NOTIZIE SPORTIVE - PER SQUADRA
# =========================================================

SPORTS_NEWS_MILAN = {
    "very_positive": [
        "Il Milan ha chiuso l'acquisto di Mateta.",
        "Il Milan vince 3-1 contro la Roma.",
        "Il Milan sconfigge l'Atalanta ai quarti di Coppa.",
        "Il Milan vince 2-1 contro il Milan a sorpresa.",
        "Il Milan batte il Frosinone per 3-1 in trasferta.",
        "Il Milan vince di misura 1-0 contro il Monza.",
        "Il Milan batte la Lazio 1-0 in una partita tesa.",
        "Il Milan vince 4-2 contro il Torino.",
        "Il Milan batte la Fiorentina 2-1 in trasferta.",
    ],
    "positive": [
        "Massimiliano Allegri guida la squadra del Milan.",
    ],
    "negative": [
        "Possibile scambio sull'asse Torino-Bologna: Holm per Joao Mario.",
        "Il Milan pareggia 0-0 in un derby teso.",
        "Il Milan perde 0-2 in casa contro il Sassuolo.",
        "Il Milan pareggia 2-2 contro l'Atalanta.",
        "Il Milan perde contro la Roma per 0-1.",
    ],
    "very_negative": [
        "L'Inter vince lo scontro diretto per 1-0.",
        "L'Inter vince il derby di andata 5-1.",
        "Il Milan perde 1-0 contro il Napoli al Maradona.",
        "L'Udinese batte il Milan per 2-1 a sorpresa.",
    ],
}

SPORTS_NEWS_INTER = {
    "very_positive": [
        "L'Inter batte 2-0 il Torino in casa.",
        "L'Inter vince facile 4-0 contro il Genoa.",
        "L'Inter vince lo scontro diretto per 1-0.",
        "L'Inter vince in goleada 6-0 contro l'Empoli.",
        "L'Inter vince il derby di andata 5-1.",
        "L'Inter batte il Napoli per 2-1 in casa.",
        "L'Inter vince 3-0 contro il Lecce in trasferta.",
        "L'Inter batte l'Udinese per 4-0 con poker di Lautaro.",
        "L'Inter batte il Bologna 1-0 con gol di Frattesi.",
        "L'Inter batte l'Atalanta 1-0 in una partita difficile.",
        "L'Inter batte la Roma per 2-0 in trasferta.",
    ],
    "positive": [
        "Chivu è il nuovo allenatore dell'Inter dopo Inzaghi.",
    ],
    "negative": [
        "Il Milan pareggia 0-0 in un derby teso.",
        "L'Inter pareggia 2-2 contro la Fiorentina in trasferta.",
        "L'Inter perde 1-2 contro il Sassuolo a San Siro.",
    ],
    "very_negative": [
        "La Juventus batte l'Inter ai rigori in Coppa.",
        "L'Udinese batte l'Inter per 4-0 in casa.",
    ],
}

SPORTS_NEWS_JUVENTUS = {
    "very_positive": [
        "La Juventus segue con interesse il giovane difensore Guessand.",
        "Douglas Luiz è ufficialmente un giocatore dell'Aston Villa.",
        "Benzema si avvicina alla Juventus, l'assist è servito.",
        "La Juventus vince 2-1 in trasferta a Lecce.",
        "La Juventus travolge la Salernitana per 5-1.",
        "La Juventus vince in rimonta 3-2 contro il Verona.",
        "La Juventus batte l'Inter ai rigori in Coppa.",
        "La Juventus batte il Napoli in uno scontro diretto.",
        "La Juventus batte la Roma per 1-0 in casa.",
        "La Juventus batte l'Udinese 3-0 in casa.",
        "La Juventus vince 2-0 contro il Frosinone.",
        "La Juventus vince 3-1 contro il Genoa in casa.",
    ],
    "positive": [
        "Spalletti è il nuovo allenatore della Juventus.",
    ],
    "negative": [
        "Rinnovo o cessione per McKennie? Il futuro è incerto.",
        "Igor Tudor ha lasciato la panchina della Juventus.",
        "La Juventus pareggia 1-1 contro il Napoli.",
        "La Juventus pareggia 0-0 in trasferta a Udine.",
        "La Juventus pareggia 1-1 contro il Bologna.",
    ],
    "very_negative": [
        "L'Udinese batte la Juventus per 1-0 in trasferta.",
    ],
}

SPORTS_NEWS_UDINESE = {
    "very_positive": [
        "L'austriaco si trasferisce in prestito dall'Udinese al club.",
        "L'Udinese batte la Lazio per 1-0 inaspettatamente.",
        "L'Udinese vince 2-1 contro il Milan a sorpresa.",
        "L'Udinese vince 1-0 contro la Juventus in trasferta.",
        "L'Udinese vince 2-0 contro il Monza in trasferta.",
        "L'Udinese batte il Sassuolo per 2-1 in trasferta.",
    ],
    "positive": [
        "Gabriele Cioffi è tra gli allenatori attualmente liberi.",
    ],
    "negative": [
        "L'Udinese perde 0-1 in casa col Bologna.",
        "L'Udinese perde 2-3 una partita pazza contro il Frosinone.",
        "L'Udinese perde malamente 4-1 contro il Cagliari.",
        "L'Udinese pareggia 0-0 in trasferta a Udine.",
        "L'Udinese pareggia 1-1 contro il Verona in casa.",
        "L'Udinese perde 0-1 contro il Torino in casa.",
        "L'Udinese perde 0-3 contro l'Inter in casa.",
        "L'Udinese pareggia 2-2 contro il Lecce in trasferta.",
    ],
    "very_negative": [
        "L'Inter batte l'Udinese per 4-0 con poker di Lautaro.",
        "La Juventus batte l'Udinese 3-0 in casa.",
    ],
}

# =========================================================
# NOTIZIE SPORTIVE GENERALI (NEUTRE)
# =========================================================

SPORTS_NEWS_GENERAL = [
    # Calciomercato e trasferimenti
    "Nkunku si avvicina a grandi passi verso la Roma.",
    "Il Nottingham Forest torna alla carica per Frattesi.",
    "Rinnovo o cessione per McKennie? Il futuro è incerto.",
    "Chiusura sessione invernale fissata per il 2 febbraio.",
    "Gasperini non alimenta voci, parla solo dei suoi giocatori.",
    "West Ham ufficializza l'arrivo di Adama Traoré dal Fulham.",
    "La Lazio ha ufficializzato l'arrivo di Maldini dall'Atalanta.",
    "Il Sudtirol ha ufficializzato l'arrivo del portiere Cragno.",
    "Clamorosa accelerazione di mercato: o lui o niente.",
    # Allenatori
    "Gattuso è il nuovo commissario tecnico dell'Italia.",
    "Stellini è il secondo di Antonio Conte al Napoli.",
    "La dirigenza ha scelto il nuovo direttore tecnico.",
    "Molti allenatori italiani stanno andando all'estero.",
    "Si cercano allenatori con esperienza e carisma.",
    "Cambio in panchina, il mondo del calcio è impazzito.",
    "Allenatori svincolati: Zidane, Xavi, Thiago Motta.",
    "Lichtsteiner ha firmato un contratto con il Basilea.",
    # Cibo e dichiarazioni
    'Rabiot: "In Italia si mangia davvero bene".',
    'Il calciatore: "La pasta è la mia passione".',
    '"Adoro la pizza napoletana, la migliore al mondo".',
    '"Il tiramisù italiano è il dolce più buono".',
    '"Mai mangiato un risotto così buono in vita mia".',
    '"La cucina italiana è arte, pura poesia".',
    '"Mi mancherà il cibo italiano quando andrò via".',
    '"Ogni piatto qui è una scoperta incredibile".',
    '"Il parmigiano reggiano è il re dei formaggi".',
    "\"L'olio d'oliva italiano è insuperabile per qualità\".",
    '"Ho scoperto il vero caffè espresso qui".',
    '"Mangio solo cibo italiano, è una garanzia".',
    '"I calciatori in Premier League mangiano come italiani".',
    '"La dieta mediterranea è il segreto della forma".',
    '"Amo l\'Italia anche per la sua incredibile cucina".',
    # Ex giocatori commentano
    'Pirlo: "Questo giovane centrocampista mi ricorda me".',
    'Del Piero: "Ha un futuro luminoso davanti a sé".',
    'Totti: "Un talento puro, farà grandi cose".',
    'Maldini: "Ha la classe dei grandi difensori".',
    'Vieri: "Può diventare un bomber di livello mondiale".',
    'Cassano: "Gioca con una leggerezza incredibile, un genio".',
    'Cannavaro: "Leader in campo, un muro invalicabile".',
    'Gattuso: "Ha grinta da vendere, un mastino a centrocampo".',
    'Costacurta: "Deve migliorare la fase difensiva, ma ha potenziale".',
    'Montella: "Vedo in lui il nuovo Pato, imprevedibile".',
    'Zola: "Tecnica sopraffina, un piacere vederlo giocare".',
    'Baggio: "Un fantasista che fa sognare i tifosi".',
    'Inzaghi: "Sempre al posto giusto al momento giusto".',
    'Ferrara: "Un difensore d\'altri tempi, roccioso e affidabile".',
    'Vialli: "Un attaccante completo, forte fisicamente e tecnicamente".',
    # Dissapori / Negativi
    "Lotito incolpa Sarri per le partenze dei giocatori.",
    "Sarri ha risposto duramente alle accuse del presidente.",
    "Alcuni giocatori non vanno d'accordo con l'allenatore.",
    "Baldini critica il mondo falso e avido del calcio.",
    '"Se non sei lecca cxxxo non vai avanti".',
    "Gasperini ha attaccato duramente dopo la partita.",
    'Mazzocchi: "I calciatori di oggi sono fantocci social".',
    "Il difensore Bremer parla di stanchezza mentale.",
    "Spalletti non è contento della prestazione della squadra.",
    "Conte si lamenta dell'orario della partita.",
    'Italiano: "Obiettivo minimo raggiunto, proviamo a fare di più".',
    "Il mister non è in totale disaccordo con la società.",
    "Molti allenatori sono attualmente senza squadra.",
    "De Laurentiis e Conte hanno visioni diverse.",
    "Il presidente e lo staff non si parlano più.",
    "Tensione nello spogliatoio dopo la sconfitta.",
]
