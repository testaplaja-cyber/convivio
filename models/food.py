"""Food system and environment state models for CONVIVIO.

This module contains dataclasses for managing:
- Food items (nutritional value, origin, storage location)
- Fridge/Pantry states (food storage containers)
- Environmental states (window cleanliness, weather, cooking, rare flags)

All classes extracted in FASE 8 (Food System Modularization) from main.py.
"""

from dataclasses import dataclass, field


@dataclass
class FoodItem:
    """Individual food item in fridge or pantry.

    Attributes:
        name: Food item name (e.g., "Pasta", "Pane", "Insalata")
        nutrition: Nutritional value provided (0.0-100.0+)
        created_game_min: Game minute when item was created/purchased
        base_quality: Quality factor (1-5), affects nutrition and taste
        source: Origin of food ("fridge", "mercato", "delivery", "recipe", "unknown")
        stored_in_fridge: True if in fridge, False if in pantry
        correct_storage: Where item should be stored ("fridge", "pantry", etc)
        correct_ingredients: Whether made with correct ingredients
        is_raw: Whether item is raw (uncooked)
        is_hot: Whether item is currently hot
    """

    name: str = ""
    nutrition: float = 0.0
    created_game_min: float = 0.0
    base_quality: int = 1
    source: str = "unknown"
    stored_in_fridge: bool = True
    correct_storage: str = "fridge"
    correct_ingredients: bool = True
    is_raw: bool = False
    is_hot: bool = False
    owner: str | None = None

    def effective_quality(self, current_game_min: float) -> int:
        """Calculate effective quality based on age and storage.

        Returns:
            Quality factor (0-5), degraded by time
        """
        from models.utils import clamp

        age_minutes = current_game_min - self.created_game_min
        decay_rate = 0.001 if self.stored_in_fridge else 0.003
        degradation = decay_rate * age_minutes
        effective = self.base_quality - degradation
        return int(clamp(effective, 0, 5))

    def temperature(self, current_game_min: float) -> str:
        """Calculate current food temperature.

        Returns:
            "hot", "warm", or "cold"
        """
        age_minutes = current_game_min - self.created_game_min
        if not self.is_hot:
            return "cold"
        if age_minutes < 30:
            return "hot"
        if age_minutes < 60:
            return "warm"
        return "cold"


@dataclass
class FridgeState:
    """State of the kitchen fridge.

    Attributes:
        items: List of FoodItem objects currently stored in fridge
    """

    items: list = field(default_factory=list)

    def seed_if_empty(self, time_min: float) -> None:
        """Initialize fridge with starter items if empty.

        Args:
            time_min: Current game minute (for item creation timestamp)
        """
        pass

    def add_item(self, item: "FoodItem") -> None:
        """Add a food item to the fridge.

        Args:
            item: FoodItem to add to fridge inventory
        """
        if item not in self.items:
            self.items.append(item)
            item.stored_in_fridge = True

    def remove_item(self, item: "FoodItem") -> bool:
        """Remove a food item from the fridge.

        Args:
            item: FoodItem to remove from fridge inventory

        Returns:
            True if item was removed, False if not found
        """
        if item in self.items:
            self.items.remove(item)
            item.stored_in_fridge = False
            return True
        return False


@dataclass
class PantryState:
    """State of the kitchen pantry/cupboard.

    Attributes:
        items: List of FoodItem objects stored in pantry
    """

    items: list = field(default_factory=list)

    def seed_if_empty(self, time_min: float) -> None:
        """Initialize pantry with starter items if empty.

        Args:
            time_min: Current game minute (for item creation timestamp)
        """
        pass

    def add_item(self, item: "FoodItem") -> None:
        """Add a food item to the pantry.

        Args:
            item: FoodItem to add to pantry inventory
        """
        if item not in self.items:
            self.items.append(item)
            item.stored_in_fridge = False

    def remove_item(self, item: "FoodItem") -> bool:
        """Remove a food item from the pantry.

        Args:
            item: FoodItem to remove from pantry inventory

        Returns:
            True if item was removed, False if not found
        """
        if item in self.items:
            self.items.remove(item)
            return True
        return False


@dataclass
class WindowState:
    """State of the apartment window (cleanliness, decoration).

    Attributes:
        dirt: Dirt accumulation level (0.0-100.0+)
        last_clean_day: Game day when window was last cleaned
        wind_chain_active: True if wind chain decoration is active
        wind_chain_step: Animation step for wind chain (0-5)
        wind_chain_start_game_min: Game minute when animation started
    """

    dirt: float = 0.0
    last_clean_day: int = 0
    wind_chain_active: bool = False
    wind_chain_step: int = 0
    wind_chain_start_game_min: float = 0.0


@dataclass
class WeatherState:
    """Current weather state affecting environment.

    Attributes:
        kind: Weather type ("sereno", "nuvoloso", "piovoso", "temporale", etc.)
        next_change_game_min: Game minute when weather will change next
    """

    kind: str = "sereno"
    next_change_game_min: float = 360.0


@dataclass
class RareState:
    """Container for rare/special state flags and events.

    Attributes:
        flags: Dictionary of boolean flags for special events/conditions
               e.g., {"first_delivery": True, "visited_shop": True}
    """

    flags: dict = field(default_factory=dict)

    def seen(self, flag_name: str) -> bool:
        """Check if a rare event has been seen.

        Args:
            flag_name: Name of the flag to check.

        Returns:
            True if flag exists and is True, False otherwise.
        """
        return bool(self.flags.get(flag_name, False))

    def mark(self, flag_name: str) -> None:
        """Mark a rare event as seen.

        Args:
            flag_name: Name of the flag to mark.
        """
        self.flags[flag_name] = True

    def mark_seen(self, flag_name: str) -> None:
        """Mark a rare event as seen (alias for mark()).

        Args:
            flag_name: Name of the flag to mark.
        """
        self.mark(flag_name)


@dataclass
@dataclass
class CookingState:
    """State of the cooking/recipe system.

    Attributes:
        is_cooking: Whether something is being cooked
        recipe_name: Name of recipe being cooked (None if not cooking)
        cooking_item: FoodItem being cooked
        start_time_game_min: Game minute when cooking started
        dirt_tick_timer: Timer for dirt accumulation
        dirt_points: Cumulative dirt on cooking area
    """

    is_cooking: bool = False
    recipe_name: str | None = None
    cooking_item: FoodItem | None = None
    start_time_game_min: float = 0.0
    dirt_tick_timer: float = 0.0
    dirt_points: int = 0

    def state(self) -> str:
        """Get current state of cooking area.

        Returns:
            "CLEAN", "DIRTY", or "CRUST"
        """
        if self.dirt_points >= 3:
            return "CRUST"
        elif self.dirt_points >= 1:
            return "DIRTY"
        return "CLEAN"

    def add_dirt(self, amount: int) -> None:
        """Add dirt to cooking area.

        Args:
            amount: Amount of dirt to add
        """
        self.dirt_points = max(0, min(4, self.dirt_points + amount))

    def clean(self) -> None:
        """Clean the cooking area completely."""
        self.dirt_points = 0
