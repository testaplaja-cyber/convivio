"""NPC character models with health tracking for disease and contagion system."""

from dataclasses import dataclass, field


@dataclass
class NPCHealth:
    """Health tracking for NPC characters."""

    person_id: int
    """Unique ID for this NPC (1+ from roommate list)."""

    name: str
    """NPC's name."""

    # Milano stats (affects disease immunity and spread)
    multitasking: int = 1
    intuito: int = 1
    leadership: int = 1
    ambizione: int = 1
    nerbo: int = 1  # Physical resilience
    opportunismo: int = 1

    # Health traits
    traits: list[str] = field(default_factory=list)
    """Special traits: 'ipocondriaco', 'schizzinoso', 'ligio_alle_regole', etc."""

    def is_hypochondriac(self) -> bool:
        """Check if NPC is hypochondriac (increases infection spread)."""
        return "ipocondriaco" in self.traits

    def is_fussy(self) -> bool:
        """Check if NPC is fussy (decreases hygiene-related diseases)."""
        return "schizzinoso" in self.traits

    def get_health_modifier(self) -> float:
        """Get health modifier for disease immunity.

        Based on Milano stats (higher = better immunity).
        Formula: (nerbo + multitasking) / 20 -> range 0.1 to 1.0

        Returns:
            Modifier between -0.2 and 0.2 for contagion probability.
        """
        # Higher stats = better health
        total_health = (self.nerbo + self.multitasking) / 2.0
        # Normalize to -0.2 to 0.2 modifier
        modifier = (total_health - 1.0) * 0.04  # Each point = 4%
        return max(-0.2, min(0.2, modifier))


@dataclass
class Roommate:
    """Complete NPC roommate definition with personality and health."""

    name: str
    """Roommate's name."""

    personality: str
    """Personality type from level definition."""

    job: str
    """Occupation."""

    traits: list[str]
    """Personality traits for health interactions."""

    def create_health_profile(self, person_id: int) -> NPCHealth:
        """Create health profile from roommate definition.

        Args:
            person_id: ID to assign in health system.

        Returns:
            NPCHealth object ready for disease tracking.
        """
        return NPCHealth(
            person_id=person_id,
            name=self.name,
            traits=self.traits,
        )
