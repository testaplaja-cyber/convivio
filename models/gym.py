"""Gym system: membership, activities, fitness tracking, and health effects."""

from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.game_engine import GameEngine


class ActivityType(Enum):
    """Types of gym activities."""

    CARDIO = "Cardio"  # Running, cycling, elliptical
    STRENGTH = "Strength"  # Weights, resistance training
    FLEXIBILITY = "Flexibility"  # Yoga, stretching
    SPORTS = "Sports"  # Basketball, swimming, etc


@dataclass
class Activity:
    """Represents a single gym activity.

    Attributes:
        name: Activity name (e.g., "Corsa 5km")
        activity_type: ActivityType enum
        duration_minutes: How long activity takes (game minutes)
        energy_cost: Energy needed to do activity (0.0-1.0)
        calorie_burn: Approximate calories burned (for future use)
        mood_boost: Frustrazione reduction (0-10 scale)
        health_effects: Dict of stat changes (energia, salute, massa_muscolare)
    """

    name: str
    activity_type: ActivityType
    duration_minutes: float
    energy_cost: float  # 0.0 to 1.0 (proportion of total energia)
    calorie_burn: float = 0.0  # For future nutritional system
    mood_boost: float = 3.0  # Default frustrazione reduction
    health_effects: dict[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate activity attributes."""
        if not 0.0 <= self.energy_cost <= 1.0:
            raise ValueError(f"Energy cost must be 0.0-1.0, got {self.energy_cost}")
        if self.duration_minutes <= 0.0:
            raise ValueError(f"Duration must be > 0, got {self.duration_minutes}")
        if self.mood_boost < 0.0:
            raise ValueError(f"Mood boost must be >= 0, got {self.mood_boost}")


@dataclass
class GymMembership:
    """Tracks gym membership status and payment.

    Attributes:
        is_active: Whether membership is currently active
        start_date: Game day membership started
        last_payment_day: Game day of last €70 payment
        total_visits: Cumulative gym visits
        consecutive_visits: Streak without missing day
        activities_done: List of (day, activity_name) tuples
    """

    is_active: bool = False
    start_date: int = 0
    last_payment_day: int = 0
    total_visits: int = 0
    consecutive_visits: int = 0
    activities_done: list[tuple[int, str]] = field(default_factory=list)

    def needs_payment(self, current_day: int) -> bool:
        """Check if monthly payment (€70) is due.

        Payment every 30 days (game days).

        Args:
            current_day: Current game day.

        Returns:
            True if payment is due.
        """
        if not self.is_active:
            return False
        days_since_payment = current_day - self.last_payment_day
        return days_since_payment >= 30


@dataclass
class GymSystem:
    """Manages gym membership, activities, and fitness tracking.

    Responsibilities:
    - Manage gym membership (€70/month)
    - Execute activities with health/fitness effects
    - Track visits and activity history
    - Apply weather modifiers to outdoor activities
    - Update player health stats (energia, salute, fitness)
    """

    game: "GameEngine"
    membership: GymMembership = field(default_factory=GymMembership)
    current_membership_cost: float = 70.0
    available_activities: dict[str, Activity] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Initialize gym system with standard activities."""
        self._initialize_activities()

    def _initialize_activities(self) -> None:
        """Create standard gym activity catalog."""
        activities = [
            # Cardio Activities
            Activity(
                name="Corsa 5km",
                activity_type=ActivityType.CARDIO,
                duration_minutes=25.0,
                energy_cost=0.7,
                calorie_burn=400.0,
                mood_boost=5.0,
                health_effects={
                    "energia": -0.7,
                    "salute": +0.3,
                    "massa_muscolare": +0.1,
                },
            ),
            Activity(
                name="Corsa 10km",
                activity_type=ActivityType.CARDIO,
                duration_minutes=50.0,
                energy_cost=0.9,
                calorie_burn=800.0,
                mood_boost=6.0,
                health_effects={
                    "energia": -0.9,
                    "salute": +0.5,
                    "massa_muscolare": +0.15,
                },
            ),
            Activity(
                name="Ellittica 30 min",
                activity_type=ActivityType.CARDIO,
                duration_minutes=30.0,
                energy_cost=0.6,
                calorie_burn=300.0,
                mood_boost=3.5,
                health_effects={
                    "energia": -0.6,
                    "salute": +0.25,
                    "massa_muscolare": +0.05,
                },
            ),
            Activity(
                name="Ciclismo 45 min",
                activity_type=ActivityType.CARDIO,
                duration_minutes=45.0,
                energy_cost=0.65,
                calorie_burn=500.0,
                mood_boost=4.0,
                health_effects={
                    "energia": -0.65,
                    "salute": +0.35,
                    "massa_muscolare": +0.2,
                },
            ),
            # Strength Training
            Activity(
                name="Pesi - Upper Body",
                activity_type=ActivityType.STRENGTH,
                duration_minutes=45.0,
                energy_cost=0.7,
                calorie_burn=300.0,
                mood_boost=4.0,
                health_effects={
                    "energia": -0.7,
                    "salute": +0.2,
                    "massa_muscolare": +0.4,
                },
            ),
            Activity(
                name="Pesi - Lower Body",
                activity_type=ActivityType.STRENGTH,
                duration_minutes=45.0,
                energy_cost=0.75,
                calorie_burn=350.0,
                mood_boost=4.5,
                health_effects={
                    "energia": -0.75,
                    "salute": +0.25,
                    "massa_muscolare": +0.45,
                },
            ),
            Activity(
                name="Full Body Workout",
                activity_type=ActivityType.STRENGTH,
                duration_minutes=60.0,
                energy_cost=0.85,
                calorie_burn=500.0,
                mood_boost=5.0,
                health_effects={
                    "energia": -0.85,
                    "salute": +0.3,
                    "massa_muscolare": +0.5,
                },
            ),
            # Flexibility/Recovery
            Activity(
                name="Yoga 45 min",
                activity_type=ActivityType.FLEXIBILITY,
                duration_minutes=45.0,
                energy_cost=0.3,
                calorie_burn=150.0,
                mood_boost=7.0,
                health_effects={
                    "energia": -0.3,
                    "salute": +0.4,
                    "massa_muscolare": 0.0,
                },
            ),
            Activity(
                name="Stretching 20 min",
                activity_type=ActivityType.FLEXIBILITY,
                duration_minutes=20.0,
                energy_cost=0.15,
                calorie_burn=50.0,
                mood_boost=3.0,
                health_effects={
                    "energia": -0.15,
                    "salute": +0.2,
                    "massa_muscolare": 0.0,
                },
            ),
            # Sports
            Activity(
                name="Nuoto 30 min",
                activity_type=ActivityType.SPORTS,
                duration_minutes=30.0,
                energy_cost=0.7,
                calorie_burn=350.0,
                mood_boost=5.5,
                health_effects={
                    "energia": -0.7,
                    "salute": +0.35,
                    "massa_muscolare": +0.25,
                },
            ),
            Activity(
                name="Calcetto",
                activity_type=ActivityType.SPORTS,
                duration_minutes=60.0,
                energy_cost=0.8,
                calorie_burn=600.0,
                mood_boost=6.5,
                health_effects={
                    "energia": -0.8,
                    "salute": +0.4,
                    "massa_muscolare": +0.3,
                },
            ),
        ]

        for activity in activities:
            self.available_activities[activity.name] = activity

    def buy_membership(self, game_day: int) -> tuple[bool, str]:
        """Purchase gym membership (€70/month).

        Args:
            game_day: Current game day.

        Returns:
            (success: bool, message: str)
        """
        if self.membership.is_active:
            return False, "Hai già un abbonamento attivo"

        # Deduct from bank (simplified - assumes money available)
        if hasattr(self.game, "bank"):
            if self.game.bank.saldo < self.current_membership_cost:
                return (
                    False,
                    f"Non hai abbastanza soldi (serve €{self.current_membership_cost:.2f})",
                )
            self.game.bank.saldo -= self.current_membership_cost

        self.membership.is_active = True
        self.membership.start_date = game_day
        self.membership.last_payment_day = game_day
        return True, f"Abbonamento palestra attivato! (€{self.current_membership_cost:.2f}/mese)"

    def pay_monthly_fee(self, game_day: int) -> tuple[bool, str]:
        """Pay monthly gym membership fee (€70).

        Called each month to renew membership.

        Args:
            game_day: Current game day.

        Returns:
            (success: bool, message: str)
        """
        if not self.membership.is_active:
            return False, "Non hai un abbonamento attivo"

        if not self.membership.needs_payment(game_day):
            days_left = 30 - (game_day - self.membership.last_payment_day)
            return (
                False,
                f"Prossimo pagamento tra {days_left} giorni",
            )

        # Deduct payment
        if hasattr(self.game, "bank"):
            if self.game.bank.saldo < self.current_membership_cost:
                self.membership.is_active = False
                return (
                    False,
                    "Non hai soldi per pagare la palestra. Abbonamento cancellato!",
                )
            self.game.bank.saldo -= self.current_membership_cost

        self.membership.last_payment_day = game_day
        return True, f"Pagamento mensile palestra: €{self.current_membership_cost:.2f}"

    def do_activity(self, activity_name: str, game_day: int) -> tuple[bool, str]:
        """Execute a gym activity.

        Applies health effects, updates stats, costs energy.
        Weather can modify outdoor activities (running).

        Disease blocking:
        - Severity >5.0: block all activities except Yoga
        - Severity >7.0: block all activities (patient in hospital)

        Args:
            activity_name: Name of activity to do.
            game_day: Current game day.

        Returns:
            (success: bool, message: str)
        """
        if not self.membership.is_active:
            return (
                False,
                "Devi avere un abbonamento attivo per accedere",
            )

        if activity_name not in self.available_activities:
            return False, f"Attività '{activity_name}' non trovata"

        activity = self.available_activities[activity_name]

        # Check for active diseases that block activity
        if hasattr(self.game, "health_system"):
            active_diseases = self.game.health_system.get_active_diseases(person_id=0)

            if active_diseases:
                max_severity = max(d.disease.severity for d in active_diseases)

                if max_severity > 7.0:
                    return False, "⚠️ Sei troppo malato! Devi andare in ospedale."

                if max_severity > 5.0:
                    # Only Yoga allowed
                    if activity.name != "Yoga 45 min":
                        disease_names = ", ".join(d.disease.name for d in active_diseases)
                        return (
                            False,
                            f"⚠️ Troppo malato({disease_names}). Solo Yoga consentito.",
                        )

        # Check if player has enough energy
        # Simplified: assume energi is in 0.0-1.0 range
        # (actual implementation depends on needs system)
        # (actual implementation depends on needs system)

        # Apply weather modifier for outdoor activities (running)
        weather_modifier = 1.0
        if "Corsa" in activity.name:
            weather_modifier = self._get_weather_modifier()

        # Apply health effects (simplified for now)
        # In full implementation: update self.game.fede.needs.energia, etc.

        # Record activity
        self.membership.activities_done.append((game_day, activity_name))
        self.membership.total_visits += 1
        self.membership.consecutive_visits += 1

        effect_text = self._format_health_effects(activity, weather_modifier)
        return True, f"✅ Completato: {activity.name}\n{effect_text}"

    def _get_weather_modifier(self) -> float:
        """Get weather modifier for outdoor activities.

        Returns:
            float: Multiplier 0.5-1.2 (bad weather = harder, nice = easier)
        """
        # Simplified weather check (full implementation uses weather system)
        # For now: assume neutral weather (1.0)
        if hasattr(self.game, "weather_system"):
            # weather_system would have weather condition
            # Could reduce efficiency in rain/snow, boost on sunny days
            return 1.0
        return 1.0

    def _format_health_effects(self, activity: Activity, weather_modifier: float) -> str:
        """Format health effect message.

        Args:
            activity: Activity executed.
            weather_modifier: Weather effect multiplier.

        Returns:
            Formatted string describing health changes.
        """
        lines = []
        lines.append(f"Tempo: {activity.duration_minutes:.0f} min")
        lines.append(f"Energia consumata: {activity.energy_cost * 100:.0f}%")
        lines.append(f"Calorie bruciate: {activity.calorie_burn:.0f}")
        lines.append(f"Umore: +{activity.mood_boost:.1f} (riduce frustrazione)")

        if activity.health_effects:
            effects = []
            for stat, change in activity.health_effects.items():
                adjusted = change * weather_modifier
                sign = "+" if adjusted > 0 else ""
                effects.append(f"{stat}: {sign}{adjusted:.2f}")
            if effects:
                lines.append("Effetti: " + ", ".join(effects))

        return "\n".join(lines)

    def get_available_activities_by_type(self, activity_type: ActivityType) -> list[Activity]:
        """Get all activities of a specific type.

        Args:
            activity_type: ActivityType to filter by.

        Returns:
            List of Activity objects.
        """
        return [
            act for act in self.available_activities.values() if act.activity_type == activity_type
        ]

    def get_activity_stats(self) -> dict[str, int | float]:
        """Get membership statistics.

        Returns:
            Dict with total_visits, consecutive_visits, days_active.
        """
        days_active = 0
        if self.membership.is_active:
            days_active = (
                self.game.time.day - self.membership.start_date if hasattr(self.game, "time") else 0
            )

        return {
            "total_visits": self.membership.total_visits,
            "consecutive_visits": self.membership.consecutive_visits,
            "days_active": max(0, days_active),
            "is_active": self.membership.is_active,
        }

    def cancel_membership(self) -> tuple[bool, str]:
        """Cancel gym membership immediately.

        Returns:
            (success: bool, message: str)
        """
        if not self.membership.is_active:
            return False, "Non hai un abbonamento attivo"

        self.membership.is_active = False
        self.membership.consecutive_visits = 0
        return True, "Abbonamento palestra cancellato"
