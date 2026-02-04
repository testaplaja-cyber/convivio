"""Italian regions database for character origins.

Ogni personaggio ha una regione di provenienza per aggiungere immersione
e variabilità culturale al gioco.
"""

# 20 Regioni italiane
ITALIAN_REGIONS = [
    "Abruzzo",
    "Basilicata",
    "Calabria",
    "Campania",
    "Emilia-Romagna",
    "Friuli-Venezia Giulia",
    "Lazio",
    "Liguria",
    "Lombardia",
    "Marche",
    "Molise",
    "Piemonte",
    "Puglia",
    "Sardegna",
    "Sicilia",
    "Toscana",
    "Trentino-Alto Adige",
    "Umbria",
    "Valle d'Aosta",
    "Veneto",
]

# Stereotipi regionali - dialetti e caratteristiche
REGION_PROFILES = {
    "Abruzzo": {
        "dialect": "abruzzese",
        "traits": ["tradizionalista", "caloroso", "legato alla famiglia"],
        "capital": "L'Aquila",
    },
    "Basilicata": {
        "dialect": "lucano",
        "traits": ["riservato", "lavoratore", "orgoglioso"],
        "capital": "Potenza",
    },
    "Calabria": {
        "dialect": "calabrese",
        "traits": ["caldo", "passionale", "socievole"],
        "capital": "Catanzaro",
    },
    "Campania": {
        "dialect": "napoletano",
        "traits": ["estroverso", "intraprendente", "ironico"],
        "capital": "Napoli",
    },
    "Emilia-Romagna": {
        "dialect": "bolognese",
        "traits": ["colto", "progressista", "imprenditoriale"],
        "capital": "Bologna",
    },
    "Friuli-Venezia Giulia": {
        "dialect": "triestino",
        "traits": ["cosmopolita", "introspettivo", "intellettuale"],
        "capital": "Trieste",
    },
    "Lazio": {
        "dialect": "romanesco",
        "traits": ["pragmatico", "cinico", "socievole"],
        "capital": "Roma",
    },
    "Liguria": {
        "dialect": "genovese",
        "traits": ["risparmiatore", "pragmatico", "navigatore"],
        "capital": "Genova",
    },
    "Lombardia": {
        "dialect": "milanese",
        "traits": ["efficiente", "affaccendato", "amichevole"],
        "capital": "Milano",
    },
    "Marche": {
        "dialect": "marchigiano",
        "traits": ["laborioso", "affidabile", "tradizionalista"],
        "capital": "Ancona",
    },
    "Molise": {
        "dialect": "molisano",
        "traits": ["riservato", "tradizionalista", "socievole"],
        "capital": "Campobasso",
    },
    "Piemonte": {
        "dialect": "piemontese",
        "traits": ["metodico", "serio", "industrioso"],
        "capital": "Torino",
    },
    "Puglia": {
        "dialect": "pugliese",
        "traits": ["caloroso", "ospitale", "orgoglioso"],
        "capital": "Bari",
    },
    "Sardegna": {
        "dialect": "sardo",
        "traits": ["indipendente", "fiero", "legato alla terra"],
        "capital": "Cagliari",
    },
    "Sicilia": {
        "dialect": "siciliano",
        "traits": ["passionale", "furbo", "legato alla famiglia"],
        "capital": "Palermo",
    },
    "Toscana": {
        "dialect": "toscano",
        "traits": ["schietto", "intellettuale", "indipendente"],
        "capital": "Firenze",
    },
    "Trentino-Alto Adige": {
        "dialect": "trentino",
        "traits": ["preciso", "metodico", "leale"],
        "capital": "Trento",
    },
    "Umbria": {
        "dialect": "umbro",
        "traits": ["contemplativo", "tradizionalista", "tranquillo"],
        "capital": "Perugia",
    },
    "Valle d'Aosta": {
        "dialect": "valdostano",
        "traits": ["indipendente", "montanaro", "riservato"],
        "capital": "Aosta",
    },
    "Veneto": {
        "dialect": "veneziano",
        "traits": ["intraprendente", "commerciante", "socievole"],
        "capital": "Venezia",
    },
}

# Frequenze regionali a Milano (per distribuzione realistica)
# Milano attrae più da nord/centro
REGION_FREQUENCY_MILANO = {
    "Lombardia": 0.20,  # Locale
    "Veneto": 0.12,
    "Piemonte": 0.10,
    "Emilia-Romagna": 0.10,
    "Toscana": 0.08,
    "Lazio": 0.07,
    "Campania": 0.06,
    "Friuli-Venezia Giulia": 0.05,
    "Marche": 0.04,
    "Liguria": 0.04,
    "Abruzzo": 0.03,
    "Calabria": 0.02,
    "Sicilia": 0.02,
    "Basilicata": 0.01,
    "Molise": 0.01,
    "Sardegna": 0.01,
    "Puglia": 0.01,
    "Umbria": 0.01,
    "Valle d'Aosta": 0.01,
    "Trentino-Alto Adige": 0.01,
}

# Conversazioni context - dialetto e tono basato su regione
DIALOGUE_VARIANTS_BY_REGION = {
    "Sicilia": {
        "greeting": "Salve, che bella giornata!",
        "farewell": "Mi piace stare con te, a presto caro!",
        "style": "caldo, familiarità",
    },
    "Campania": {
        "greeting": "Aje'! Come stai?",
        "farewell": "Vabbè, ciao a dopo!",
        "style": "ironico, espansivo",
    },
    "Lombardia": {
        "greeting": "Ciao, come va?",
        "farewell": "Ci vediamo, tieni sempre d'occhio il lavoro!",
        "style": "diretto, pratico",
    },
    "Toscana": {
        "greeting": "Buonasera, che novità?",
        "farewell": "Ciao, stammi bene!",
        "style": "schietto, sincero",
    },
    "Lazio": {
        "greeting": "Ehhh, che ne dici?",
        "farewell": "Vabe', magari dopo.",
        "style": "ironico, pragmatico",
    },
}
