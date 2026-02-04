# =========================================================
# CONFIG
# =========================================================
FPS = 60

# Time
REAL_SECONDS_PER_GAME_MINUTE = 3.0
GAME_MINUTES_PER_REAL_SECOND = 1.0 / REAL_SECONDS_PER_GAME_MINUTE  # 0.333...
DAYS = ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"]

# Needs
DAILY_MEALS_REQUIRED = 3.0
DAILY_SLEEP_REQUIRED_HOURS = 9.0

# Hygiene / bathroom (0..1)
HYGIENE_DECAY_PER_GAME_MIN = 0.00055
BATHROOM_RISE_PER_GAME_MIN = 0.00075
FRU_FROM_LOW_HYGIENE_PER_MIN = 0.0007
FRU_FROM_HIGH_BATHROOM_PER_MIN = 0.0010

# Delivery (Cibo d'asporto: 4-12 secondi reali = 12-36 minuti gioco)
DELIVERY_MEAN_REAL_SECONDS = 4.0
DELIVERY_MIN_REAL_SECONDS = 2.0
DELIVERY_MAX_REAL_SECONDS = 12.0

# Spesa: 30 minuti di gioco = 90 secondi reali
SPESA_DELIVERY_GAME_MINUTES = 30.0
SPESA_DELIVERY_REAL_SECONDS = SPESA_DELIVERY_GAME_MINUTES * REAL_SECONDS_PER_GAME_MINUTE  # 90s real

DELIVERY_WAIT_GAME_MINUTES = 10.0
DELIVERY_WAIT_REAL_SECONDS = DELIVERY_WAIT_GAME_MINUTES * REAL_SECONDS_PER_GAME_MINUTE  # 30s real

DELIVERY_FEE_MIN = 10.0
DELIVERY_FEE_MAX = 15.0

# Food quality model
# 0=low, 1=mid, 2=high. Effective quality decays over time, slower in fridge.
FOOD_DECAY_MINUTES_PER_QUALITY = 220.0
FOOD_DECAY_FRIDGE_MULT = 0.38
FOOD_DECAY_WRONG_LOCATION_MULT = 3.0  # 3x faster decay if stored in wrong place

# Events
EVENT_CHECK_MIN_REAL_SECONDS = 30.0
EVENT_CHECK_MAX_REAL_SECONDS = 60.0
EVENT_COOLDOWN_REAL_SECONDS = 60.0
EVENT_BASE_PROB_DAY = 0.22
EVENT_BASE_PROB_NIGHT = 0.30

FORCED_EVENT_EVERY_GAME_HOURS = 5
FORCED_EVENT_EVERY_GAME_MINUTES = FORCED_EVENT_EVERY_GAME_HOURS * 60  # 300

# News
NEWS_CHECK_FREQUENCY_MINUTES = 120  # Check for new articles every game-time hours
SPORTS_NEWS_WEEKEND_PROB = 0.50  # 50% chance of sports news on weekend
MILAN_MOOD_WIN = 0.15  # +15% morale reduction (negative frustration)
MILAN_MOOD_LOSS = -0.15  # -15% morale (positive frustration)
MILAN_MOOD_DRAW = 0.05  # ±5% random

# Lottery
LOTTERY_TICKET_COST = 3.0
LOTTERY_NUMBERS_COUNT = 6
LOTTERY_DRAW_DAYS = [0, 2, 4]  # Lunedì, Mercoledì, Venerdì
LOTTERY_DRAW_HOUR = 20  # Ora estrazione (game time)
LOTTERY_WINNINGS = {
    4: 250.0,
    5: 1000.0,
    6: 1000000.0,
}

# House dirt / escalation (tavolo)
DIRT_TICK_REAL_SECONDS = 45.0
PASSIVE_FRU_DIRTY = 0.01
PASSIVE_FRU_CRUST = 0.03

# Weather / window
WEATHER_CHANGE_MIN_GAME_MIN = 180
WEATHER_CHANGE_MAX_GAME_MIN = 360

# Save
SAVE_PATH = "save_state.json"
# =========================================================
# COLORS (UI Rendering)
# =========================================================
BG = (20, 20, 20)  # Dark background
TEXT = (255, 255, 255)  # White text
MUTED = (150, 150, 150)  # Gray text
ROOM_COL = (60, 40, 30)  # Brown room color
OBJ_SOLID = (100, 100, 100)  # Gray for solid objects
OBJ_PASS = (200, 100, 50)  # Orange for passable objects
TABLE_CLEAN = (150, 120, 80)  # Light brown for clean table
TABLE_DIRTY = (100, 80, 50)  # Darker brown for dirty table
TABLE_CRUST = (60, 50, 30)  # Very dark for crusted table
WC_COL = (200, 200, 200)  # Light gray for toilet
SHOWER_COL = (150, 200, 220)  # Light blue for shower
WINDOW_COL = (180, 200, 220)  # Light blue-gray for window
DOOR_COL = (120, 80, 40)  # Dark brown for door
PANEL = (40, 40, 60)  # Dark blue-gray for dialogue panel
DIM = (100, 100, 100)  # Dim gray for unselected items
