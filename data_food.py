# =========================================================
# FOOD DATA
# =========================================================
HOT_FOODS = {"Pizza", "Kebab"}
DELIVERY_MENU = [
    ("Pizza", 1.00, True),
    ("Kebab", 1.00, True),
    ("Poke", 0.85, False),
    ("Sushi", 0.80, False),
    ("Offerta del giorno", 0.95, None),
    ("Pasto Veg", 0.90, False),
    ("Bubble Tea (1)", 0.40, False),
    ("Bubble Tea (3)", 0.70, False),
    ("Jalapa Klinkers", 0.00, False),
    ("Sierra Nevada", 0.00, False),
    # Schimicata notturna: prezzo dinamico, calcolato al momento dell'ordine
    ("Schimicata notturna", 0.75, None),
    # SPESA (ingredienti)
    ("Latte Fresco", 0.20, False),
    ("Pane", 0.15, False),
    ("Pasta di semola", 0.30, False),
    ("Uova (6)", 0.45, False),
    ("Riso", 0.50, False),
    ("Pollo", 1.00, False),
    ("Carne Bovina", 1.50, False),
    ("Passata Pomodoro", 0.40, False),
    ("Olio EVO", 0.60, False),
    ("Parmigiano", 0.80, False),
    ("Mele", 0.25, False),
    ("Patate", 0.30, False),
    ("Pomodori", 0.35, False),
    ("Caffè Macinato", 0.40, False),
    ("Acqua Minerale", 0.10, False),
]

# Prezzi (coerenti, non perfettamente realistici)
PRICE_MAP = {
    "Pizza": 9.0,
    "Kebab": 6.0,
    "Poke": 12.0,
    "Sushi": 14.0,
    "Offerta del giorno": 10.0,
    "Pasto Veg": 13.0,
    "Bubble Tea (1)": 6.0,
    "Bubble Tea (3)": 11.0,
    "Jalapa Klinkers": 50.0,
    "Sierra Nevada": 100.0,
    "Schimicata notturna": 19.0,  # Base price (varia dinamicamente)
    # SPESA
    "Latte Fresco": 1.53,
    "Pane": 2.54,
    "Pasta di semola": 1.15,
    "Uova (6)": 2.15,
    "Riso": 2.91,
    "Pollo": 11.26,
    "Carne Bovina": 20.20,
    "Passata Pomodoro": 2.41,
    "Olio EVO": 7.93,
    "Parmigiano": 14.03,
    "Mele": 2.49,
    "Patate": 2.19,
    "Pomodori": 3.45,
    "Caffè Macinato": 3.10,
    "Acqua Minerale": 0.51,
}

# Menu speciale (delivery "Altro")
ALTRO_MENU = ["Jalapa Klinkers", "Sierra Nevada"]

# Effetti temporanei del menu "Altro"
ALTRO_EFFECTS = {
    "Jalapa Klinkers": {
        "duration_days": 5,
        "hunger_drift_per_min": -0.0009,
        "sleep_drift_per_min": -0.0007,
        "frustrazione_drift_per_min": -0.0004,
        "expire_frustrazione": 0.0,
        "label": "Jalapa Klinkers",
    },
    "Sierra Nevada": {
        "duration_days": 2,
        "hunger_drift_per_min": 0.0008,
        "sleep_drift_per_min": 0.0007,
        "frustrazione_drift_per_min": 0.0,
        "expire_frustrazione": 1.1,
        "label": "Sierra Nevada",
    },
}

# Fridge seed foods (name, nutrition, base_quality)
FRIDGE_SEED_FOODS = [
    ("Pasta fredda", 0.80, 1),
    ("Yogurt", 0.40, 1),
    ("Mela", 0.30, 1),
    ("Avanzi", 0.60, 0),
]

# Pantry seed foods (name, nutrition, base_quality)
PANTRY_SEED_FOODS = [
    ("Acqua Minerale", 0.05, 1),  # 5% di fame ridotta = 0.15 pasti
    ("Pane", 0.10, 1),  # 10% di fame ridotta = 0.3 pasti
    ("Formaggio", 0.12, 1),  # 12% di fame ridotta = 0.36 pasti
]

# Ingredienti commestibili crudi (non richiedono cottura)
RAW_EDIBLE_INGREDIENTS = {
    "Pane",
    "Latte Fresco",
    "Mele",
    "Pomodori",
    "Acqua Minerale",
    "Parmigiano",
    "Caffè Macinato",
}

# Food ingredient storage locations (correct_storage: "fridge" or "pantry")
FOOD_STORAGE_LOCATIONS = {
    # FRIGO
    "Latte Fresco": "fridge",
    "Uova (6)": "fridge",
    "Pollo": "fridge",
    "Carne Bovina": "fridge",
    "Parmigiano": "fridge",
    "Mele": "fridge",  # Can be outside but better in fridge
    "Pomodori": "fridge",  # Only if very ripe or in summer
    # DISPENSA
    "Pasta di semola": "pantry",
    "Riso": "pantry",
    "Passata Pomodoro": "pantry",
    "Olio EVO": "pantry",
    "Caffè Macinato": "pantry",
    "Patate": "pantry",
    "Pane": "pantry",
    "Acqua Minerale": "pantry",
}

# Nutrizione ingredienti (da DELIVERY_MENU)
INGREDIENT_NUTRITION = {
    "Latte Fresco": 0.20,
    "Pane": 0.15,
    "Pasta di semola": 0.30,
    "Uova (6)": 0.45,
    "Riso": 0.50,
    "Pollo": 1.00,
    "Carne Bovina": 1.50,
    "Passata Pomodoro": 0.40,
    "Olio EVO": 0.60,
    "Parmigiano": 0.80,
    "Mele": 0.25,
    "Patate": 0.30,
    "Pomodori": 0.35,
    "Caffè Macinato": 0.40,
    "Acqua Minerale": 0.10,
}

# Abbreviazioni ingredienti per il menu
INGREDIENT_ABBR = {
    "Latte Fresco": "L.fr",
    "Pane": "Pan",
    "Pasta di semola": "P.sem",
    "Uova (6)": "Uov",
    "Riso": "Ris",
    "Pollo": "Pol",
    "Carne Bovina": "C.bov",
    "Passata Pomodoro": "Pass",
    "Olio EVO": "Olio",
    "Parmigiano": "Parm",
    "Mele": "Mel",
    "Patate": "Pat",
    "Pomodori": "Pom",
    "Caffè Macinato": "Caffè",
    "Acqua Minerale": "Acq",
}

# Recipes (name, [(ingredient, qty), ...], nutrition=None (calculated), game_minutes_to_cook)
RECIPES = {
    "Pasta al Pomodoro": (
        [("Pasta di semola", 1), ("Passata Pomodoro", 1), ("Olio EVO", 1)],
        None,
        15,
    ),
    "Risotto ai Funghi": (
        [("Riso", 1), ("Olio EVO", 1), ("Parmigiano", 1)],
        None,
        20,
    ),
    "Scaloppine": (
        [("Carne Bovina", 1), ("Olio EVO", 1), ("Pane", 1)],
        None,
        18,
    ),
    "Pollo alla Piastra": (
        [("Pollo", 1), ("Olio EVO", 1)],
        None,
        16,
    ),
    "Uova al Tegamino": (
        [("Uova (6)", 1), ("Olio EVO", 1), ("Pane", 1)],
        None,
        8,
    ),
    "Pasta e Patate": (
        [("Pasta di semola", 1), ("Patate", 1), ("Olio EVO", 1)],
        None,
        22,
    ),
    "Insalata": (
        [("Pomodori", 2), ("Olio EVO", 1)],
        None,
        5,
    ),
    "Minestra": (
        [("Passata Pomodoro", 1), ("Pasta di semola", 1), ("Olio EVO", 1)],
        None,
        18,
    ),
    "Frittata": (
        [("Uova (6)", 2), ("Olio EVO", 1), ("Pane", 1)],
        None,
        12,
    ),
    "Parmigiana": (
        [("Pomodori", 2), ("Parmigiano", 1), ("Olio EVO", 1), ("Pane", 1)],
        None,
        25,
    ),
}
