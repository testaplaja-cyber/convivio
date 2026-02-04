# Architecture Documentation

## System Overview

CONVIVIO is a co-living simulation game built with Python and Pygame, featuring:
- Event-driven architecture with Intent pattern
- Modular system design
- NPC AI with needs simulation
- Social relationship dynamics
- Economic simulation

## Core Architecture

### Intent Pattern

The game uses a Command/Intent pattern for state mutations:

```
User Action → Intent → IntentRouter → System Handler → State Change
```

**Intent Flow:**
1. UI/Input generates `Intent` object
2. `IntentRouter.apply(intent)` routes to appropriate handler
3. Handler mutates game state
4. Systems emit new Intents if needed

**Example:**
```python
# User orders food delivery
intent = Intent(
    intent_type=IntentType.DELIVERY_ORDER,
    payload={"selection": "Pizza"},
    source="phone_ui"
)
game.intent_router.apply(intent)
```

### Module Structure

```
CONVIVIO/
├── core/               # Core engine
│   ├── game_engine.py  # Base engine, initialization
│   ├── intent_router.py # Intent → handler routing
│   ├── systems_registry.py # System lifecycle management
│   └── resource_manager.py # Asset loading
├── systems/            # Game systems (modular logic)
│   ├── cooking.py      # Recipe & food system
│   ├── delivery.py     # Delivery mechanics
│   ├── social_system.py # NPC relationships
│   ├── health.py       # Disease & health
│   ├── needs.py        # Hunger, sleep, hygiene
│   └── events.py       # Random events
├── models/             # Data models
│   ├── character.py    # Character, Needs, MILANO stats
│   ├── game_state.py   # TimeState, HouseState, etc.
│   ├── game_events.py  # Event, Choice, Dialogue
│   ├── food.py         # FoodItem, quality decay
│   └── intents.py      # Intent, IntentType enum
├── handlers/           # High-level action handlers
│   ├── menu_handler.py # Menu navigation
│   ├── delivery_handler.py # Delivery orchestration
│   └── lottery_handler.py # Lottery system
├── ui/                 # User interface
│   ├── phone.py        # Phone UI menus
│   ├── phone_controller.py # Phone state management
│   └── game_dialogs.py # Dialogue rendering
├── config/             # Configuration
│   └── constants.py    # Game constants
└── main.py             # Game class, main loop

```

## Key Systems

### 1. Needs System
Manages character survival stats (hunger, sleep, hygiene, bathroom)
- Decay over time based on real seconds
- Critical thresholds trigger events
- Trait modifiers affect rates

### 2. Social System
NPC-to-NPC and Player-to-NPC relationships
- Convivenza levels (0-100 → 6 tiers)
- Faction formation
- Mood states (irritato, soddisfatto, etc.)

### 3. Cooking System
Recipe validation, ingredient consumption, quality decay
- 30min cook time for recipes, 10min for simple foods
- Dirt accumulation on stove
- Burn mechanics after max time

### 4. Event System
Random and scheduled events based on stats/time
- Probability modifiers (day/night, stats)
- Seasonal disease triggers
- Rare event tracking

### 5. Delivery System
Food ordering and NPC theft mechanics
- Owner-tagged deliveries
- Pending queue → personal storage
- Opportunistic theft by NPCs

## State Management

### Persistent State (Save/Load)
- Character stats (needs, MILANO, traits)
- Inventory, learned recipes
- Bank balance, lottery history
- NPC states, relationships
- House dirt, weather, window state

### Runtime State
- Active dialogues
- Cooking timers
- Event cooldowns
- UI state (phone open, selected menu)

## Extension Points

### Adding a New System
1. Create `systems/new_system.py`
2. Implement `update(state, dt) -> list[Intent]`
3. Register in `SystemsRegistry`
4. Define new IntentTypes if needed
5. Add handlers in `IntentRouter`

### Adding New Content
- **Recipes**: Edit `data_food.py`
- **Events**: Edit `systems/events_system_extended.py`
- **Dialogues**: Edit `data/dialogues_social.json`
- **NPCs**: Edit `models/meta.py` ROOMMATES_LEVEL_X

## Performance Considerations
- Image caching in ResourceManager
- Delta time for frame-independent updates
- Limited history sizes (max 10 bank transactions, etc.)
- Lazy loading of dialogue data

## Testing Strategy
- Unit tests for core systems (cooking, delivery, social)
- Integration tests for save/load roundtrip
- Smoke tests for critical paths
- Mock objects for pygame-dependent code

## Future Improvements
- [ ] Reduce main.py size (currently 6257 lines)
- [ ] Increase test coverage to 60%+
- [ ] Full English naming migration
- [ ] Custom exception hierarchy
- [ ] Profiling and optimization pass
