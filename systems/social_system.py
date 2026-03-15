"""
Social Ecosystem System.

Manages NPC-to-NPC and Player-to-NPC relationships (Convivenza).
Tracks affinity, faction formation, and influence learning.
"""

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any


class ConvivenzaLevel(IntEnum):
    """6-level coexistence states (0-100 scale)."""

    BELLIGERANT = 0  # 0-9: Active sabotage
    UNCIVIL = 1  # 10-24: Refusal to communicate
    QUESTIONABLE = 2  # 25-44: Passive frustration
    CIVIL = 3  # 45-64: Neutral interactions
    PLEASANT = 4  # 65-84: Positive dialogues
    BROTHERHOOD = 5  # 85-100: Resource sharing, buffs


class MoodType(IntEnum):
    """Lightweight, temporary mood flags."""

    NEUTRAL = 0
    IRRITATO = 1
    SODDISFATTO = 2
    IN_ANSIA = 3


@dataclass
class MoodState:
    """Temporary mood flag with time-to-live (minutes)."""

    mood: MoodType = MoodType.NEUTRAL
    remaining_minutes: int = 0


def convivenza_from_score(score: float) -> ConvivenzaLevel:
    """Map 0-100 affinity score to ConvivenzaLevel."""
    score = max(0, min(100, score))
    if score >= 85:
        return ConvivenzaLevel.BROTHERHOOD
    elif score >= 65:
        return ConvivenzaLevel.PLEASANT
    elif score >= 45:
        return ConvivenzaLevel.CIVIL
    elif score >= 25:
        return ConvivenzaLevel.QUESTIONABLE
    elif score >= 10:
        return ConvivenzaLevel.UNCIVIL
    else:
        return ConvivenzaLevel.BELLIGERANT


@dataclass
class SocialEdge:
    """Relationship between two characters (person_a -> person_b)."""

    person_a: str
    person_b: str
    affinity_score: float = 50.0  # 0-100
    learning_influence: float = 0.0  # -1 to +1
    faction_name: str | None = None
    interaction_count: int = 0
    conflict_count: int = 0
    cooperation_count: int = 0

    def update_convivenza(self) -> None:
        """Update convivenza level based on affinity."""
        # Convivenza is now a computed property, no need to store it
        return None

    @property
    def convivenza(self) -> ConvivenzaLevel:
        """Get current convivenza level."""
        return convivenza_from_score(self.affinity_score)


@dataclass
class Faction:
    """Faction: group of aligned people."""

    name: str
    members: set[str] = field(default_factory=set)
    shared_values: set[str] = field(default_factory=set)
    common_enemies: set[str] = field(default_factory=set)
    cohesion: float = 0.5  # 0-1
    formation_tick: int = 0


@dataclass
class SocialState:
    """Global social state of the house."""

    relationships: dict[str, SocialEdge] = field(default_factory=dict)
    factions: dict[str, Faction] = field(default_factory=dict)
    moods: dict[str, MoodState] = field(default_factory=dict)
    density_ratio: float = 0.0  # people / rooms
    global_frustration_modifier: float = 1.0
    house_conflict_level: float = 0.0  # 0-100

    def set_mood(self, person_name: str, mood: MoodType, duration_minutes: int) -> None:
        """Set mood with TTL (minutes)."""
        self.moods[person_name] = MoodState(mood=mood, remaining_minutes=duration_minutes)

    def update_moods(self, delta_minutes: int) -> None:
        """Decay moods and reset to neutral when expired."""
        if delta_minutes <= 0:
            return
        for _person, mood_state in self.moods.items():
            mood_state.remaining_minutes -= delta_minutes
            if mood_state.remaining_minutes <= 0:
                mood_state.mood = MoodType.NEUTRAL
                mood_state.remaining_minutes = 0

    def get_relationship(self, person_a: str, person_b: str) -> SocialEdge | None:
        """Get relationship between two people (directional)."""
        key = f"{person_a}-{person_b}"
        return self.relationships.get(key)

    def add_relationship(self, person_a: str, person_b: str, affinity: float = 50.0) -> SocialEdge:
        """Create or update relationship between two people."""
        affinity = max(0.0, min(100.0, affinity))
        key = f"{person_a}-{person_b}"
        edge = SocialEdge(
            person_a=person_a,
            person_b=person_b,
            affinity_score=affinity,
        )
        edge.update_convivenza()
        self.relationships[key] = edge
        return edge

    def modify_affinity(self, person_a: str, person_b: str, delta: float) -> None:
        """Modify affinity between two people."""
        edge = self.get_relationship(person_a, person_b)
        if edge:
            edge.affinity_score = max(0.0, min(100.0, edge.affinity_score + delta))
            edge.update_convivenza()

    def can_form_faction(self, members: set[str], shared_values: set[str]) -> bool:
        """Check if a faction can form based on affinity."""
        if len(members) < 2:
            return False
        # Check that all pairs have at least PLEASANT relationship
        for m1 in members:
            for m2 in members:
                if m1 != m2:
                    edge = self.get_relationship(m1, m2)
                    if not edge or edge.convivenza < ConvivenzaLevel.PLEASANT:
                        return False
        return True

    def apply_learning_influence(
        self,
        learner: str,
        mentor: str,
        mentor_stats: dict[str, int] | None = None,
    ) -> None:
        """Apply learning influence: if BROTHERHOOD, learn from mentor."""
        edge = self.get_relationship(learner, mentor)
        if edge and edge.convivenza == ConvivenzaLevel.BROTHERHOOD:
            edge.learning_influence = min(1.0, edge.learning_influence + 0.1)

    def apply_rejection_influence(
        self,
        rejector: str,
        rejected: str,
        rejected_traits: set[str] | None = None,
    ) -> None:
        """Apply rejection influence: if BELLIGERANT, become opposite."""
        edge = self.get_relationship(rejector, rejected)
        if edge and edge.convivenza == ConvivenzaLevel.BELLIGERANT:
            edge.learning_influence = max(-1.0, edge.learning_influence - 0.1)

    def calculate_global_stress(self, num_people: int, num_rooms: int) -> None:
        """Calculate density stress and global frustration modifier."""
        if num_rooms > 0:
            self.density_ratio = num_people / num_rooms

            # Level 9 (Convento: 3 people/room) causes stress
            if self.density_ratio > 1.5:
                modifier = 1.0 + (self.density_ratio - 1.5) * 0.5
                self.global_frustration_modifier = modifier
            else:
                self.global_frustration_modifier = 1.0

    def calculate_conflict_level(self) -> float:
        """Calculate house_conflict_level (0-100) from all relationships."""
        if not self.relationships:
            return 0.0

        conflict_sum = 0.0
        for edge in self.relationships.values():
            # BELLIGERANT contributes full conflict (100)
            # UNCIVIL contributes 75, etc.
            if edge.convivenza == ConvivenzaLevel.BELLIGERANT:
                conflict_sum += 100.0
            elif edge.convivenza == ConvivenzaLevel.UNCIVIL:
                conflict_sum += 75.0
            elif edge.convivenza == ConvivenzaLevel.QUESTIONABLE:
                conflict_sum += 50.0
            # CIVIL, PLEASANT, BROTHERHOOD reduce conflict

        avg_conflict = conflict_sum / max(1, len(self.relationships))
        self.house_conflict_level = max(0.0, min(100.0, avg_conflict))
        return self.house_conflict_level

    def _update_mood_flags(self) -> None:
        """Update mood flags based on convivenza levels."""
        for _person_a, edge in list(self.relationships.items()):
            if edge.convivenza == ConvivenzaLevel.BELLIGERANT:
                self.set_mood(edge.person_a, MoodType.IRRITATO, 10)
                self.set_mood(edge.person_b, MoodType.IRRITATO, 10)
            elif edge.convivenza == ConvivenzaLevel.PLEASANT:
                self.set_mood(edge.person_a, MoodType.SODDISFATTO, 5)


class SocialSystem:
    """Main system for managing social relationships and factions."""

    def __init__(self) -> None:
        """Initialize social system."""
        self.state = SocialState()
        self.dialogue_history: dict[str, list[str]] = {}

    def update(
        self,
        inhabitants: dict[str, Any] | Any,
        house_state: dict[str, Any] | float,
    ) -> list:
        """
        Update social state each game tick.

        Supports two call signatures for compatibility:
        - update(inhabitants: Dict[str, obj], house_state: Dict)
        - update(state: Game, dt: float)  # new-style (SystemsRegistry)

        Args:
            inhabitants: Dict of {name: NPC/Player character} or Game instance
            house_state: Dict with num_people/num_rooms/etc. or dt float

        Returns:
            Empty list (social system currently doesn't generate intents)
        """
        # Backwards/forwards compatibility: detect if caller passed a Game
        # instance (new-style signature used by SystemsRegistry). If so,
        # extract inhabitants and a lightweight house_state from the game.
        if not isinstance(inhabitants, dict):
            # Assume it's the Game object
            game = inhabitants
            inhabitants = getattr(game, "characters", {})
            house_state = {
                "num_people": len(inhabitants),
                "num_rooms": getattr(game, "current_level", 1),
            }

        # Extract num_people and num_rooms from house_state
        if isinstance(house_state, dict):
            num_people = house_state.get("num_people", 1)
            num_rooms = house_state.get("num_rooms", 1)
        else:
            # If house_state is float (dt), use defaults
            num_people = len(inhabitants) if isinstance(inhabitants, dict) else 1
            num_rooms = 1

        # Update social mechanics
        self.state.calculate_global_stress(num_people, num_rooms)
        self.state.calculate_conflict_level()
        self.state._update_mood_flags()

        # Return empty list (no intents generated by social system)
        return []

    def initialize_relationships(self, inhabitants: dict[str, Any]) -> None:
        """Initialize relationships for all inhabitants."""
        inhabitant_list = list(inhabitants.keys())
        for i, person_a in enumerate(inhabitant_list):
            for person_b in inhabitant_list[i + 1 :]:
                # Default: neutral (50 affinity)
                self.state.add_relationship(person_a, person_b, affinity=50.0)
                self.state.add_relationship(person_b, person_a, affinity=50.0)

    def get_convivenza_level(self, person_a: str, person_b: str) -> ConvivenzaLevel:
        """Get convivenza level between two people."""
        edge = self.state.get_relationship(person_a, person_b)
        if edge:
            return edge.convivenza
        return ConvivenzaLevel.CIVIL  # Default

    def log_interaction(self, person_a: str, person_b: str, interaction_type: str) -> None:
        """Log an interaction between two people."""
        edge = self.state.get_relationship(person_a, person_b)
        if edge:
            edge.interaction_count += 1
            if interaction_type == "conflict":
                edge.conflict_count += 1
            elif interaction_type == "cooperation":
                edge.cooperation_count += 1
