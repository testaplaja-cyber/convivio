"""Costanti di gioco centralizzate."""

# =========================================================
# TIME & GAME LOOP
# =========================================================
FPS = 60
REAL_SECONDS_PER_GAME_MINUTE = 3.0
GAME_MINUTES_PER_REAL_SECOND = 1.0 / REAL_SECONDS_PER_GAME_MINUTE

# Days of the week
DAYS = [
    "Lunedì",
    "Martedì",
    "Mercoledì",
    "Giovedì",
    "Venerdì",
    "Sabato",
    "Domenica",
]

# =========================================================
# NEEDS & CHARACTER
# =========================================================
DAILY_MEALS_REQUIRED = 3.0
DAILY_SLEEP_REQUIRED_HOURS = 9.0

# Hygiene / bathroom decay rates (0..1)
HYGIENE_DECAY_PER_GAME_MIN = 0.00055
BATHROOM_RISE_PER_GAME_MIN = 0.00075
FRU_FROM_LOW_HYGIENE_PER_MIN = 0.0007
FRU_FROM_HIGH_BATHROOM_PER_MIN = 0.0010

# =========================================================
# DELIVERY
# =========================================================
DELIVERY_MEAN_REAL_SECONDS = 4.0
DELIVERY_MIN_REAL_SECONDS = 2.0
DELIVERY_MAX_REAL_SECONDS = 12.0
DELIVERY_WAIT_GAME_MINUTES = 10.0
DELIVERY_WAIT_REAL_SECONDS = DELIVERY_WAIT_GAME_MINUTES * REAL_SECONDS_PER_GAME_MINUTE
DELIVERY_FEE_MIN = 10.0
DELIVERY_FEE_MAX = 15.0

# Spesa (grocery): 30 minuti di gioco = 90 secondi reali
SPESA_DELIVERY_GAME_MINUTES = 30.0
SPESA_DELIVERY_REAL_SECONDS = SPESA_DELIVERY_GAME_MINUTES * REAL_SECONDS_PER_GAME_MINUTE

# =========================================================
# FOOD & COOKING
# =========================================================
# Quality decay
FOOD_DECAY_MINUTES_PER_QUALITY = 220.0
FOOD_DECAY_FRIDGE_MULT = 0.38
FOOD_DECAY_WRONG_LOCATION_MULT = 3.0

# =========================================================
# EVENTS
# =========================================================
EVENT_CHECK_MIN_REAL_SECONDS = 30.0
EVENT_CHECK_MAX_REAL_SECONDS = 60.0
EVENT_COOLDOWN_REAL_SECONDS = 60.0
EVENT_BASE_PROB_DAY = 0.22
EVENT_BASE_PROB_NIGHT = 0.30
FORCED_EVENT_EVERY_GAME_HOURS = 5
FORCED_EVENT_EVERY_GAME_MINUTES = FORCED_EVENT_EVERY_GAME_HOURS * 60

# =========================================================
# NEWS
# =========================================================
NEWS_CHECK_FREQUENCY_MINUTES = 120
SPORTS_NEWS_WEEKEND_PROB = 0.50
MILAN_MOOD_WIN = 0.15  # +15% morale reduction (negative frustration)
MILAN_MOOD_LOSS = -0.15
MILAN_MOOD_DRAW = 0.05

# =========================================================
# LOTTERY
# =========================================================
LOTTERY_TICKET_COST = 3.0
LOTTERY_NUMBERS_COUNT = 6
LOTTERY_DRAW_DAYS = [0, 2, 4]  # Lunedì, Mercoledì, Venerdì
LOTTERY_DRAW_HOUR = 20
LOTTERY_WINNINGS = {
    4: 650.0,
    5: 8000.0,
    6: 1000000.0,
}

# =========================================================
# HOUSE
# =========================================================
DIRT_TICK_REAL_SECONDS = 45.0
PASSIVE_FRU_DIRTY = 0.01
PASSIVE_FRU_CRUST = 0.03

# =========================================================
# WEATHER
# =========================================================
WEATHER_CHANGE_MIN_GAME_MIN = 180
WEATHER_CHANGE_MAX_GAME_MIN = 360

# =========================================================
# COLORS
# =========================================================
BG = (30, 25, 25)
TEXT = (255, 255, 255)
MUTED = (200, 200, 200)
ROOM_COL = (180, 165, 140)
OBJ_SOLID = (120, 80, 60)
OBJ_PASS = (100, 100, 120)
TABLE_CLEAN = (140, 130, 100)
TABLE_DIRTY = (100, 85, 60)
TABLE_CRUST = (50, 40, 30)
WC_COL = (180, 200, 220)
SHOWER_COL = (100, 180, 220)
WINDOW_COL = (80, 140, 180)
DOOR_COL = (120, 90, 60)
PANEL = (90, 90, 100)
DIM = (50, 50, 50)

# =========================================================
# SAVE SYSTEM
# =========================================================
SAVE_PATH = "save_state.json"
