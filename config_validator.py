"""Configuration validator for CONVIVIO game.

Validates all game constants at startup to ensure:
- All values are within valid ranges
- No negative values where inappropriate
- All referenced constants exist
- Configuration consistency

Run automatically on game startup to catch config errors early.

Extends: config/constants.py
Validates: All game configuration values
"""

from collections.abc import Callable
from pathlib import Path
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from config import (
    BATHROOM_RISE_PER_GAME_MIN,
    DAILY_MEALS_REQUIRED,
    DAILY_SLEEP_REQUIRED_HOURS,
    DAYS,
    DELIVERY_FEE_MAX,
    DELIVERY_FEE_MIN,
    DELIVERY_MAX_REAL_SECONDS,
    DELIVERY_MEAN_REAL_SECONDS,
    DELIVERY_MIN_REAL_SECONDS,
    DELIVERY_WAIT_GAME_MINUTES,
    DIRT_TICK_REAL_SECONDS,
    FPS,
    FRU_FROM_HIGH_BATHROOM_PER_MIN,
    FRU_FROM_LOW_HYGIENE_PER_MIN,
    HYGIENE_DECAY_PER_GAME_MIN,
    LOTTERY_DRAW_DAYS,
    LOTTERY_DRAW_HOUR,
    LOTTERY_NUMBERS_COUNT,
    LOTTERY_TICKET_COST,
    LOTTERY_WINNINGS,
    PASSIVE_FRU_CRUST,
    PASSIVE_FRU_DIRTY,
    WEATHER_CHANGE_MAX_GAME_MIN,
    WEATHER_CHANGE_MIN_GAME_MIN,
)

# ============================================================================
# Validation Rules
# ============================================================================


class ValidationRule:
    """Single validation rule for a configuration value.

    Attributes:
        name: Name of the constant being validated
        value: The actual value from config
        constraints: List of (predicate, error_message) tuples
    """

    def __init__(self, name: str, value: Any) -> None:
        """Initialize validation rule.

        Args:
            name: Configuration constant name
            value: Value to validate
        """
        self.name: str = name
        self.value: Any = value
        self.constraints: list[tuple[Callable[[Any], bool], str]] = []
        self.errors: list[str] = []

    def must_be_positive(self) -> "ValidationRule":
        """Constraint: value must be > 0."""
        self.constraints.append((lambda v: v > 0, f"{self.name} must be positive"))
        return self

    def must_be_non_negative(self) -> "ValidationRule":
        """Constraint: value must be >= 0."""
        self.constraints.append((lambda v: v >= 0, f"{self.name} must be non-negative"))
        return self

    def must_be_in_range(self, min_val: float, max_val: float) -> "ValidationRule":
        """Constraint: value must be between min_val and max_val.

        Args:
            min_val: Minimum acceptable value
            max_val: Maximum acceptable value
        """
        self.constraints.append(
            (
                lambda v: min_val <= v <= max_val,
                f"{self.name} must be in range [{min_val}, {max_val}]",
            )
        )
        return self

    def must_be_greater_than(self, other_val: float) -> "ValidationRule":
        """Constraint: value must be > other_val.

        Args:
            other_val: Value to compare against
        """
        self.constraints.append((lambda v: v > other_val, f"{self.name} must be > {other_val}"))
        return self

    def must_be_less_than(self, other_val: float) -> "ValidationRule":
        """Constraint: value must be < other_val.

        Args:
            other_val: Value to compare against
        """
        self.constraints.append((lambda v: v < other_val, f"{self.name} must be < {other_val}"))
        return self

    def must_contain_values(self, required: list[Any]) -> "ValidationRule":
        """Constraint: list must contain all required values.

        Args:
            required: List of required values
        """
        self.constraints.append(
            (
                lambda v: all(r in v for r in required),
                f"{self.name} must contain all of {required}",
            )
        )
        return self

    def validate(self) -> bool:
        """Run all constraints and collect errors.

        Returns:
            True if all constraints pass, False otherwise
        """
        self.errors = []
        for predicate, error_msg in self.constraints:
            try:
                if not predicate(self.value):
                    self.errors.append(error_msg)
            except Exception as e:
                self.errors.append(f"{error_msg} (Exception: {e})")
        return len(self.errors) == 0


# ============================================================================
# Validation Suite
# ============================================================================


class ConfigValidator:
    """Validates all game configuration constants.

    Checks:
    - Game loop constants (FPS, days, time)
    - Character needs (meals, sleep, hygiene)
    - Delivery system (costs, timing)
    - Lottery system (tickets, winnings)
    - Weather/house system (decay rates)
    """

    def __init__(self) -> None:
        """Initialize validator."""
        self.rules: list[ValidationRule] = []
        self.failed_rules: list[ValidationRule] = []

    def add_rule(self, rule: ValidationRule) -> None:
        """Add a validation rule.

        Args:
            rule: ValidationRule to add
        """
        self.rules.append(rule)

    def _setup_game_loop_rules(self) -> None:
        """Setup validation for game loop constants."""
        # FPS must be reasonable
        self.add_rule(ValidationRule("FPS", FPS).must_be_in_range(30, 240))

        # Days of week list must have 7 days
        self.add_rule(ValidationRule("DAYS", DAYS).must_contain_values([]))  # Just check it exists
        if len(DAYS) != 7:
            rule = ValidationRule("DAYS length", len(DAYS))
            rule.errors = ["DAYS must have exactly 7 days"]
            self.failed_rules.append(rule)

    def _setup_needs_rules(self) -> None:
        """Setup validation for character needs constants."""
        # Daily requirements
        self.add_rule(
            ValidationRule("DAILY_MEALS_REQUIRED", DAILY_MEALS_REQUIRED)
            .must_be_positive()
            .must_be_in_range(1.0, 10.0)
        )

        self.add_rule(
            ValidationRule("DAILY_SLEEP_REQUIRED_HOURS", DAILY_SLEEP_REQUIRED_HOURS)
            .must_be_positive()
            .must_be_in_range(6.0, 16.0)
        )

        # Decay rates (small positive numbers)
        self.add_rule(
            ValidationRule("HYGIENE_DECAY_PER_GAME_MIN", HYGIENE_DECAY_PER_GAME_MIN)
            .must_be_positive()
            .must_be_in_range(0.00001, 0.1)
        )

        self.add_rule(
            ValidationRule("BATHROOM_RISE_PER_GAME_MIN", BATHROOM_RISE_PER_GAME_MIN)
            .must_be_positive()
            .must_be_in_range(0.00001, 0.1)
        )

        # Frustration rates
        self.add_rule(
            ValidationRule("FRU_FROM_LOW_HYGIENE_PER_MIN", FRU_FROM_LOW_HYGIENE_PER_MIN)
            .must_be_positive()
            .must_be_in_range(0.00001, 0.1)
        )

        self.add_rule(
            ValidationRule("FRU_FROM_HIGH_BATHROOM_PER_MIN", FRU_FROM_HIGH_BATHROOM_PER_MIN)
            .must_be_positive()
            .must_be_in_range(0.00001, 0.1)
        )

    def _setup_delivery_rules(self) -> None:
        """Setup validation for delivery system constants."""
        self.add_rule(
            ValidationRule("DELIVERY_MEAN_REAL_SECONDS", DELIVERY_MEAN_REAL_SECONDS)
            .must_be_positive()
            .must_be_in_range(0.5, 30.0)
        )

        self.add_rule(
            ValidationRule("DELIVERY_MIN_REAL_SECONDS", DELIVERY_MIN_REAL_SECONDS)
            .must_be_positive()
            .must_be_less_than(DELIVERY_MEAN_REAL_SECONDS)
        )

        self.add_rule(
            ValidationRule("DELIVERY_MAX_REAL_SECONDS", DELIVERY_MAX_REAL_SECONDS)
            .must_be_positive()
            .must_be_greater_than(DELIVERY_MEAN_REAL_SECONDS)
        )

        self.add_rule(
            ValidationRule("DELIVERY_WAIT_GAME_MINUTES", DELIVERY_WAIT_GAME_MINUTES)
            .must_be_positive()
            .must_be_in_range(1.0, 60.0)
        )

        self.add_rule(
            ValidationRule("DELIVERY_FEE_MIN", DELIVERY_FEE_MIN)
            .must_be_non_negative()
            .must_be_in_range(0.0, 100.0)
        )

        self.add_rule(
            ValidationRule("DELIVERY_FEE_MAX", DELIVERY_FEE_MAX)
            .must_be_greater_than(DELIVERY_FEE_MIN)
            .must_be_in_range(DELIVERY_FEE_MIN, 100.0)
        )

    def _setup_lottery_rules(self) -> None:
        """Setup validation for lottery system constants."""
        self.add_rule(
            ValidationRule("LOTTERY_TICKET_COST", LOTTERY_TICKET_COST)
            .must_be_positive()
            .must_be_in_range(0.5, 100.0)
        )

        self.add_rule(
            ValidationRule("LOTTERY_NUMBERS_COUNT", LOTTERY_NUMBERS_COUNT)
            .must_be_positive()
            .must_be_in_range(5, 20)
        )

        # Draw days should be valid day indices (0-6)
        if not all(0 <= day <= 6 for day in LOTTERY_DRAW_DAYS):
            rule = ValidationRule("LOTTERY_DRAW_DAYS", LOTTERY_DRAW_DAYS)
            rule.errors = ["LOTTERY_DRAW_DAYS must contain day indices 0-6"]
            self.failed_rules.append(rule)

        self.add_rule(
            ValidationRule("LOTTERY_DRAW_HOUR", LOTTERY_DRAW_HOUR).must_be_in_range(0, 23)
        )

        # Winnings must be positive
        for matches, prize in LOTTERY_WINNINGS.items():
            self.add_rule(ValidationRule(f"LOTTERY_WINNINGS[{matches}]", prize).must_be_positive())

    def _setup_weather_house_rules(self) -> None:
        """Setup validation for weather and house system constants."""
        self.add_rule(
            ValidationRule("WEATHER_CHANGE_MIN_GAME_MIN", WEATHER_CHANGE_MIN_GAME_MIN)
            .must_be_positive()
            .must_be_in_range(30, 480)
        )

        self.add_rule(
            ValidationRule("WEATHER_CHANGE_MAX_GAME_MIN", WEATHER_CHANGE_MAX_GAME_MIN)
            .must_be_greater_than(WEATHER_CHANGE_MIN_GAME_MIN)
            .must_be_in_range(WEATHER_CHANGE_MIN_GAME_MIN, 1440)
        )

        self.add_rule(
            ValidationRule("DIRT_TICK_REAL_SECONDS", DIRT_TICK_REAL_SECONDS)
            .must_be_positive()
            .must_be_in_range(10.0, 300.0)
        )

        self.add_rule(
            ValidationRule("PASSIVE_FRU_DIRTY", PASSIVE_FRU_DIRTY)
            .must_be_positive()
            .must_be_in_range(0.001, 0.1)
        )

        self.add_rule(
            ValidationRule("PASSIVE_FRU_CRUST", PASSIVE_FRU_CRUST)
            .must_be_positive()
            .must_be_in_range(0.001, 0.1)
        )

    def validate_all(self) -> bool:
        """Run all validation rules.

        Returns:
            True if all rules pass, False otherwise
        """
        # Setup all rules
        self._setup_game_loop_rules()
        self._setup_needs_rules()
        self._setup_delivery_rules()
        self._setup_lottery_rules()
        self._setup_weather_house_rules()

        # Validate
        for rule in self.rules:
            if not rule.validate():
                self.failed_rules.append(rule)

        return len(self.failed_rules) == 0

    def print_results(self) -> None:
        """Print validation results to console."""
        if len(self.failed_rules) == 0:
            print("\n" + "=" * 70)
            print("[OK] CONFIG VALIDATION: ALL CHECKS PASSED")
            print("=" * 70)
            print(f"\nValidated {len(self.rules)} configuration constants")
            print("Game configuration is consistent and valid.")
            return

        print("\n" + "=" * 70)
        print("[FAIL] CONFIG VALIDATION: ERRORS FOUND")
        print("=" * 70)
        print(f"\n{len(self.failed_rules)}/{len(self.rules)} validation rules failed:\n")

        for rule in self.failed_rules:
            print(f"  ✗ {rule.name}")
            for error in rule.errors:
                print(f"    - {error}")

        print("\n" + "=" * 70)
        print("Fix the configuration errors above in config/constants.py")
        print("=" * 70 + "\n")


# ============================================================================
# Public API
# ============================================================================


def validate_config() -> bool:
    """Validate all game configuration constants.

    Called automatically on game startup.

    Returns:
        True if validation passes, False if errors found
    """
    validator = ConfigValidator()
    success = validator.validate_all()
    validator.print_results()
    return success


# ============================================================================
# Testing
# ============================================================================

if __name__ == "__main__":
    print("Running CONVIVIO Configuration Validator...\n")
    success = validate_config()

    if not success:
        print("\n[WARNING] Configuration validation failed!")
        print("Please fix the errors above before running the game.")
        sys.exit(1)
    else:
        print("\n[OK] Configuration validation successful!")
        print("Game is ready to run.\n")
        sys.exit(0)
