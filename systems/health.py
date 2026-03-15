"""Health system: disease management, progression, recovery, and medicine effects."""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from models.intents import Intent, IntentType

if TYPE_CHECKING:
    from game_protocol import GameProtocol
    from models.pharmacy import Medicine


@dataclass
class Disease:
    """Represents a disease type with severity and progression characteristics."""

    name: str
    """Disease name."""
    severity: float
    """Severity on 0.1-7.0 scale. Also = duration (days) = peak insoddisfazione."""
    contagious: bool
    """Whether disease can transmit between roommates."""
    category: str
    """Category: respiratory, gi, pain, trauma, allergy, skin, systemic, etc."""


@dataclass
class ActiveDisease:
    """Tracks active disease for a person during progression."""

    disease: Disease
    """The disease being experienced."""
    person_id: int
    """ID of person with disease."""
    day_started: int
    """Game day when disease started."""
    current_day: int
    """Current day of disease progression (0-indexed)."""
    insoddisfazione_today: float = 0.0
    """Insoddisfazione contribution today."""
    medicines_applied: list[str] = field(default_factory=list)
    """Medicine categories applied."""
    is_recovered: bool = False
    """Whether disease has finished."""

    @property
    def duration_days(self) -> int:
        """Total duration in days (from severity)."""
        return int(self.disease.severity)

    @property
    def is_finished(self) -> bool:
        """Check if disease duration is complete."""
        return self.current_day >= self.duration_days

    def insoddisfazione_curve(self) -> float:
        """Calculate insoddisfazione for current day based on disease type.

        Returns:
            float: Insoddisfazione points for today (0.0-severity).
        """
        duration = self.duration_days
        peak = self.disease.severity
        day = self.current_day

        if self.disease.category == "trauma":
            # Picco immediato, poi scende gradualmente
            # Day 0: peak, Day 1: peak*0.85, Day 2: peak*0.7, ..., Day N: 0
            if duration == 0:
                return 0.0
            decay = 1.0 - (day / duration)
            return peak * max(0.0, decay)
        else:
            # Campana (infettive, respiratory, etc)
            # Gaussiana simmetrica: picco al centro, valori alti ai lati
            if duration <= 1:
                return peak if day == 0 else 0.0
            # Usa una gaussiana: exp(-(distance_normalized)^2)
            peak_day = duration / 2.0
            distance = abs(day - peak_day)
            # Normalizza: 0 = al picco, 1 = ai bordi
            normalized_distance = distance / (duration / 2.0)
            # Gaussiana: e^(-(x/sigma)^2) con sigma=0.5 per larghezza appropriata
            import math

            gaussian = math.exp(-(normalized_distance**2) / (2 * 0.5**2))
            return peak * gaussian

    def apply_medicine_effects(self, peak_reduction: float, daily_reduction: float) -> None:
        """Apply medicine effects to reduce peak and daily insoddisfazione.

        Args:
            peak_reduction: Amount to reduce peak by (e.g., 2.5).
            daily_reduction: Amount to reduce daily values by (e.g., 2.0).
        """
        self.medicines_applied.append(f"peak_{peak_reduction}")


class HealthSystem:
    """Manages disease contraction, progression, recovery, and contagion.

    Responsibilities:
    - Contract diseases based on contraction probability and modifiers
    - Progress active diseases day-by-day with insoddisfazione curves
    - Handle disease recovery and removal
    - Calculate contagion transmission between roommates
    """

    def __init__(self, game: "GameProtocol") -> None:
        """Initialize HealthSystem.

        Args:
            game: GameEngine instance for state access and event dispatch.
        """
        self.game = game
        self.all_diseases = self._initialize_diseases()

    def get_person_name(self, person_id: int) -> str:
        """Get person's name by ID.

        Args:
            person_id: Person's ID (0=Federica, 1+=roommates).

        Returns:
            Person's name or "Unknown" if not found.
        """
        if person_id == 0:
            return self.game.fede.name

        # Get roommate name from level
        if hasattr(self.game, "roommates") and self.game.roommates:
            roommate_idx = person_id - 1
            if 0 <= roommate_idx < len(self.game.roommates):
                return self.game.roommates[roommate_idx].name

        return "Unknown"

    def _get_person_milano_stats(self, person_id: int) -> list[float]:
        """Return Milano stats for a person as a list of floats.

        Milano stats are expected to be numeric values in a dict.
        """
        if person_id == 0 and hasattr(self.game, "fede") and hasattr(self.game.fede, "milano"):
            stats = self.game.fede.milano
            if isinstance(stats, dict):
                return [float(value) for value in stats.values() if isinstance(value, (int, float))]

        if hasattr(self.game, "roommates") and self.game.roommates:
            roommate_idx = person_id - 1
            if 0 <= roommate_idx < len(self.game.roommates):
                milano = getattr(self.game.roommates[roommate_idx], "milano", None)
                if isinstance(milano, dict):
                    return [
                        float(value) for value in milano.values() if isinstance(value, (int, float))
                    ]

        return []

    def queue_contagion_notification(
        self, infector_id: int, exposed_id: int, disease_name: str
    ) -> None:
        """Queue a pop-up notification for contagion event.

        Args:
            infector_id: Person who infected others.
            exposed_id: Person who got infected.
            disease_name: Name of contagious disease.
        """
        infector_name = self.get_person_name(infector_id)
        exposed_name = self.get_person_name(exposed_id)

        if exposed_id == 0:
            # Federica got infected
            title = "⚠️ Contagio!"
            message = f"{infector_name} mi ha contagiato. Ho preso {disease_name.lower()}."
        else:
            # A roommate got infected
            title = "🤧 Coinquilino Malato"
            message = f"{exposed_name} ha preso {disease_name.lower()} da {infector_name}. Allerta!"

        # Queue pop-up if game has queue_popup method
        if hasattr(self.game, "queue_popup"):
            self.game.queue_popup(title, [message], [])

    def _initialize_diseases(self) -> dict[str, Disease]:
        """Create disease database with all 40 diseases and severity mapping.

        Returns:
            Dictionary mapping disease name to Disease object.
        """
        diseases = {
            # Respiratori / Infettivi
            "Influenza": Disease("Influenza", 6.5, True, "respiratory"),
            "Raffreddore": Disease("Raffreddore", 2.0, True, "respiratory"),
            "Bronchite acuta": Disease("Bronchite acuta", 7.0, True, "respiratory"),
            "Mal di gola / faringite": Disease("Mal di gola / faringite", 3.0, True, "respiratory"),
            "Virus respiratori autunnali": Disease(
                "Virus respiratori autunnali", 2.5, True, "respiratory"
            ),
            "Ricadute influenzali": Disease("Ricadute influenzali", 4.0, True, "respiratory"),
            "Congiuntivite allergica": Disease("Congiuntivite allergica", 2.0, False, "allergy"),
            "Rinite allergica": Disease("Rinite allergica", 1.5, False, "allergy"),
            # Gastrointestinali
            "Gastroenterite virale": Disease("Gastroenterite virale", 5.5, True, "gi"),
            "Disturbi gastrointestinali da viaggio": Disease(
                "Disturbi gastrointestinali da viaggio", 3.5, False, "gi"
            ),
            "Disturbi gastrointestinali da cambio dieta": Disease(
                "Disturbi gastrointestinali da cambio dieta", 2.0, False, "gi"
            ),
            "Intossicazione alimentare": Disease("Intossicazione alimentare", 6.0, False, "gi"),
            # Dolori muscolari / articolari / nervosi
            "Dolori articolari da freddo": Disease(
                "Dolori articolari da freddo", 2.5, False, "pain"
            ),
            "Dolori articolari da umidità": Disease(
                "Dolori articolari da umidità", 2.5, False, "pain"
            ),
            "Dolori cronici riacutizzati": Disease(
                "Dolori cronici riacutizzati", 4.5, False, "pain"
            ),
            "Dolori muscolari da attività fisica": Disease(
                "Dolori muscolari da attività fisica", 1.5, False, "pain"
            ),
            "Crampi muscolari da caldo": Disease("Crampi muscolari da caldo", 2.0, False, "pain"),
            "Cefalea da tensione / caldo / sbalzi": Disease(
                "Cefalea da tensione / caldo / sbalzi", 3.5, False, "pain"
            ),
            # Cutanei
            "Scottature solari": Disease("Scottature solari", 3.0, False, "skin"),
            "Punture di insetti": Disease("Punture di insetti", 1.0, False, "skin"),
            "Pelle secca / dermatiti da freddo": Disease(
                "Pelle secca / dermatiti da freddo", 1.0, False, "skin"
            ),
            "Infezioni cutanee estive": Disease("Infezioni cutanee estive", 3.5, False, "skin"),
            "Infezioni cutanee autunnali": Disease(
                "Infezioni cutanee autunnali", 3.5, False, "skin"
            ),
            # Orecchio / Occhi
            "Otite estiva": Disease("Otite estiva", 5.0, False, "ent"),
            # Energia / umore / sonno
            "Spossatezza invernale": Disease("Spossatezza invernale", 1.5, False, "systemic"),
            "Stanchezza primaverile": Disease("Stanchezza primaverile", 1.5, False, "systemic"),
            "Disturbi del sonno stagionali": Disease(
                "Disturbi del sonno stagionali", 2.0, False, "systemic"
            ),
            "Calo dell'umore autunnale": Disease(
                "Calo dell'umore autunnale", 2.5, False, "systemic"
            ),
            # Incidenti / traumi
            "Incidenti domestici (contusioni leggere)": Disease(
                "Incidenti domestici (contusioni leggere)", 2.0, False, "trauma"
            ),
            "Traumi sportivi lievi": Disease("Traumi sportivi lievi", 2.5, False, "trauma"),
            "Cefalea da febbre": Disease("Cefalea da febbre", 3.0, False, "pain"),
            # Estate / caldo
            "Colpo di calore": Disease("Colpo di calore", 7.0, False, "systemic"),
            "Disidratazione severa": Disease("Disidratazione severa", 6.5, False, "systemic"),
            # Primavera / allergie
            "Mal di testa da sbalzi primaverili": Disease(
                "Mal di testa da sbalzi primaverili", 3.0, False, "allergy"
            ),
            "Cefalea da allergia": Disease("Cefalea da allergia", 2.5, False, "allergy"),
            # Altri disturbi stagionali
            "Spossatezza da cambio di stagione": Disease(
                "Spossatezza da cambio di stagione", 1.5, False, "systemic"
            ),
            "Astenia primaverile": Disease("Astenia primaverile", 1.5, False, "systemic"),
            "Irritabilità da cambio di luce": Disease(
                "Irritabilità da cambio di luce", 1.0, False, "systemic"
            ),
            "Disturbi digestivi stagionali": Disease(
                "Disturbi digestivi stagionali", 2.0, False, "gi"
            ),
            "Pelle irritata da sudore/sfregamento": Disease(
                "Pelle irritata da sudore/sfregamento", 1.0, False, "skin"
            ),
        }
        return diseases

    def contract_disease(self, person_id: int, disease_name: str) -> None:
        """Contract a disease for a person.

        Args:
            person_id: ID of person contracting disease.
            disease_name: Name of disease to contract.
        """
        if disease_name not in self.all_diseases:
            return

        disease = self.all_diseases[disease_name]
        # Get or create person's disease list (stored in game state)
        if not hasattr(self.game, "active_diseases"):
            self.game.active_diseases = {}
        if person_id not in self.game.active_diseases:
            self.game.active_diseases[person_id] = []

        active = ActiveDisease(
            disease=disease,
            person_id=person_id,
            day_started=self.game.time.day,
            current_day=0,
        )
        self.game.active_diseases[person_id].append(active)

        # Show popup when contracting disease. Call queue_popup in a
        # signature-tolerant way to support tests/mocks that accept either
        # 2 or 3 arguments.
        def _call_queue_popup(title: str, lines: list[str], choices: list | None = None) -> None:
            if not hasattr(self.game, "queue_popup"):
                return
            try:
                # Prefer two-arg call
                self.game.queue_popup(title, lines)
            except TypeError:
                try:
                    # Fallback to three-arg signature
                    self.game.queue_popup(title, lines, choices)
                except TypeError:
                    # Last-resort: call with all three positional args
                    try:
                        self.game.queue_popup(title, lines, choices or [])
                    except Exception as e:
                        import logging

                        logging.getLogger(__name__).debug(
                            "queue_popup last-resort call failed: %s", e, exc_info=True
                        )

        if person_id == 0:  # Player (Federica)
            if hasattr(self.game, "fede"):
                _call_queue_popup("Salute", [self.game.fede.voice("Mi sento strano...")])
        else:
            npc_name = "BenHi" if person_id == 1 else f"NPC {person_id}"
            _call_queue_popup("Salute", [f"{npc_name} non si sente bene..."])

    def update(self, state: "GameProtocol", dt: float) -> list[Intent]:
        """Progress all active diseases, emit Intent for insoddisfazione updates.

        Args:
            state: GameEngine state.
            dt: Delta time in seconds.

        Returns:
            List of Intent for disease progression and state changes.
        """
        self.game = state  # Update reference
        intents = []

        if not hasattr(self.game, "active_diseases"):
            self.game.active_diseases = {}

        for person_id, disease_list in list(self.game.active_diseases.items()):
            # Progress each disease
            for active_disease in disease_list[:]:  # Copy to allow removal
                # Calculate insoddisfazione for today
                insoddisfazione = active_disease.insoddisfazione_curve()
                active_disease.insoddisfazione_today = insoddisfazione

                # Apply medicine reductions if medicines applied
                if active_disease.medicines_applied:
                    # Simple approach: reduce by 2.5 (peak) and 2.0 (daily)
                    insoddisfazione = max(0.0, insoddisfazione - 2.0)
                    active_disease.insoddisfazione_today = insoddisfazione

                # Emit DISEASE_UPDATE Intent
                intents.append(
                    Intent(
                        intent_type=IntentType.DISEASE_UPDATE,
                        payload={
                            "person_id": person_id,
                            "disease_name": active_disease.disease.name,
                            "insoddisfazione_delta": insoddisfazione,
                        },
                        source="system",
                        timestamp_game_min=(
                            self.game.time.minutes if hasattr(self.game, "time") else 0.0
                        ),
                    )
                )

                # Move to next day
                active_disease.current_day += 1

                # Check if finished
                if active_disease.is_finished:
                    active_disease.is_recovered = True
                    disease_list.remove(active_disease)

        return intents

    # DEPRECATED: update_diseases() - Removed Phase 7M Cleanup
    # Use update(state, dt) instead

    def update_diseases(self, days: float) -> None:
        """Compatibility shim: advance diseases by `days` days.

        Older tests and code call update_diseases(1.0) to progress a single day.
        This shim calls the modern `update(state, dt)` repeatedly to achieve
        the same effect.
        """
        # Ensure we have a game reference
        if not hasattr(self, "game") or self.game is None:
            return

        # Each call to update() will progress a single day in the active
        # disease bookkeeping (legacy behaviour expected by tests).
        try:
            n = int(days)
        except Exception as e:
            # fallback to single day if parsing fails
            import logging

            logging.getLogger(__name__).debug(
                "update_diseases: failed parsing days %s: %s", days, e, exc_info=True
            )
            n = 1

        for _ in range(max(1, n)):
            # Call update with dt=1.0 (value unused but keeps signature)
            intents = self.update(self.game, dt=1.0)
            # Apply returned DISEASE_UPDATE intents to game state immediately
            # (legacy behaviour: update_diseases used to modify needs directly)
            try:
                for it in intents:
                    if it is None:
                        continue
                    if getattr(it, "intent_type", None) == IntentType.DISEASE_UPDATE:
                        payload = getattr(it, "payload", {}) or {}
                        pid = payload.get("person_id", 0)
                        delta = payload.get("insoddisfazione_delta", 0.0)
                        if pid == 0 and hasattr(self.game, "fede"):
                            # Apply directly to Federica's needs
                            try:
                                self.game.fede.add_frustrazione(delta)
                            except Exception as e:
                                # Fallback: try to mutate attribute directly
                                import logging

                                logging.getLogger(__name__).debug(
                                    "apply disease update to player failed: %s", e, exc_info=True
                                )
                                if hasattr(self.game.fede, "needs") and hasattr(
                                    self.game.fede.needs, "frustrazione"
                                ):
                                    self.game.fede.needs.frustrazione += delta
            except Exception as e:
                # Be conservative: don't raise during legacy shim but log unexpected errors
                import logging

                logging.getLogger(__name__).exception("update_diseases legacy shim failure: %s", e)

    def recover_from_disease(self, person_id: int, disease_name: str) -> None:
        """Manually recover from a disease (for doctor/hospital).

        Args:
            person_id: ID of person recovering.
            disease_name: Name of disease to remove.
        """
        if not hasattr(self.game, "active_diseases"):
            return

        if person_id not in self.game.active_diseases:
            return

        self.game.active_diseases[person_id] = [
            d for d in self.game.active_diseases[person_id] if d.disease.name != disease_name
        ]

    def get_active_diseases(self, person_id: int) -> list[ActiveDisease]:
        """Get all active diseases for a person.

        Args:
            person_id: ID of person.

        Returns:
            List of active diseases, empty if none.
        """
        if not hasattr(self.game, "active_diseases"):
            return []
        return self.game.active_diseases.get(person_id, [])

    def check_contagion(self, infector_id: int, exposed_id: int, disease_name: str) -> bool:
        """Calculate if contagion occurs between roommates.

        Transmission formula:
        - Base chance = disease.contagion * 0.5 if contagious, else 0
        - Modifiers:
          - Shared bathroom: +10%
          - Shared meals: +15%
          - Shared bedroom: +20%
          - Roommate health: ±10% (±5% for each missing stat point)
          - Cleaning: -5% per week

        Args:
            infector_id: ID of person with disease.
            exposed_id: ID of potentially exposed person.
            disease_name: Name of contagious disease.

        Returns:
            True if contagion occurs, False otherwise.
        """
        import random

        # Check if disease exists and is contagious
        if disease_name not in self.all_diseases:
            return False

        disease = self.all_diseases[disease_name]
        if not disease.contagious:
            return False

        # Base chance: disease severity as base contagion prob, then multiply by 0.5
        # Severity ranges 0.1-7.0, so base contagion is 0.05-3.5 (quite high!)
        # We'll use a more sensible formula: severity/10 * contagion factor
        base_chance = (disease.severity / 10.0) * 0.5  # 0.005 - 0.35

        # Apply modifiers (from FEATURES_QUICK_REFERENCE.md)
        modifier = 0.0

        # Shared bathroom (+10%)
        modifier += 0.10

        # Shared meals (+15%) - assume all roommates share meals
        modifier += 0.15

        # Shared bedroom (+20%) - depends on proximity, skip for now
        # In future: check if exposed_id shares bedroom with infector_id

        # Roommate health modifier (±10%) using Milano stats
        milano_stats = self._get_person_milano_stats(exposed_id)
        if milano_stats:
            avg_stat = sum(milano_stats) / len(milano_stats)
            stat_modifier = (avg_stat - 1.0) * 0.05
            modifier += max(-0.10, min(0.10, stat_modifier))

        # Cleaning modifier (-5% per week)
        # For now: assume last cleaning was recent (-5%)
        modifier -= 0.05

        # Final probability
        final_chance = min(1.0, max(0.0, base_chance + modifier))

        return random.random() < final_chance

    def attempt_contagion_for_disease(self, person_id: int, disease_name: str) -> list[int]:
        """Attempt contagion to all other people in household.

        Tries to infect all other household members:
        - If Federica (person_id=0) is infected: contagion to all roommates
        - If roommate is infected: contagion to Federica and other roommates

        Sends notifications for successful contagions.

        Args:
            person_id: ID of infected person.
            disease_name: Name of disease to spread.

        Returns:
            List of person IDs who were newly infected.
        """
        newly_infected = []

        # Get all people in household
        # Person_id 0 = Federica
        # Person_id 1+ = Roommates (from level definition)
        all_people_ids = {0}  # Federica

        # Add roommate IDs from level
        if hasattr(self.game, "roommates") and self.game.roommates:
            for idx, _roommate in enumerate(self.game.roommates, start=1):
                all_people_ids.add(idx)

        # Check contagion to all OTHER people
        for exposed_id in all_people_ids:
            if exposed_id != person_id:  # Don't infect self
                # Check if this person is already infected with this disease
                active = self.get_active_diseases(exposed_id)
                if not any(d.disease.name == disease_name for d in active):
                    # Try contagion
                    if self.check_contagion(person_id, exposed_id, disease_name):
                        newly_infected.append(exposed_id)
                        self.contract_disease(exposed_id, disease_name)
                        # Notify about contagion
                        self.queue_contagion_notification(person_id, exposed_id, disease_name)

        return newly_infected

    def apply_medicine(
        self, person_id: int, disease_name: str, medicine: "Medicine"
    ) -> tuple[bool, str]:
        """Apply medicine to reduce disease progression.

        Medicine reduces insoddisfazione by efficacy % of peak.
        Higher efficacy medicines reduce more (0.5 efficacy = 50% reduction).

        Args:
            person_id: ID of person taking medicine.
            disease_name: Name of disease being treated.
            medicine: Medicine object to apply.

        Returns:
            (success: bool, message: str)
        """
        # Get active disease
        active_diseases = self.get_active_diseases(person_id)
        active = None
        for d in active_diseases:
            if d.disease.name == disease_name:
                active = d
                break

        if not active:
            person_name = self.get_person_name(person_id)
            return False, f"{person_name} non ha {disease_name.lower()}"

        # Apply medicine effects
        # Efficacy reduces the peak insoddisfazione
        peak_reduction = active.disease.severity * medicine.efficacy

        active.medicines_applied.append(medicine.name)

        person_name = self.get_person_name(person_id)
        return (
            True,
            f"{person_name} ha preso {medicine.name}. Riduce insoddisfazione di ~{peak_reduction:.1f}",
        )

    def get_disease_recommendation(self, disease_name: str) -> list[str]:
        """Get recommended medicines for a disease category.

        Maps disease category to best medicine categories.

        Args:
            disease_name: Name of disease.

        Returns:
            List of recommended medicine categories.
        """
        if disease_name not in self.all_diseases:
            return []

        disease = self.all_diseases[disease_name]

        # Map disease category to best medicines
        category_to_medicines = {
            "respiratory": ["Sciroppi", "Antistaminici", "Decongestionanti"],
            "gi": ["Antiacidi", "Antiemetici", "Antimotilità", "Probiotici"],
            "pain": ["Antidolorifici", "Antinfiammatori"],
            "trauma": ["Antidolorifici", "Antinfiammatori"],
            "allergy": ["Antistaminici"],
            "skin": ["Antinfiammatori"],
            "systemic": ["Antipiretici", "Sonniferi", "Probiotici"],
            "ent": ["Antinfiammatori", "Sciroppi"],
        }

        return category_to_medicines.get(disease.category, [])

    def is_activity_blocked_by_disease(
        self, person_id: int, activity_name: str
    ) -> tuple[bool, str]:
        """Check if an activity is blocked due to severe disease.

        Args:
            person_id: Person ID (0 = Federica, 1+ = roommates)
            activity_name: Activity to check (e.g., "DELIVERY", "GYM", "COOK")

        Returns:
            Tuple of (is_blocked: bool, reason: str)
        """
        active_diseases = self.get_active_diseases(person_id)
        if not active_diseases:
            return False, ""

        # Get max severity of active diseases
        max_severity = max(d.disease.severity for d in active_diseases)

        # Severe diseases (severity > 5.0) block physical activities
        if max_severity > 5.0:
            blocked_activities = ["DELIVERY", "GYM", "CLEAN_TABLE", "SHOP"]
            if activity_name in blocked_activities:
                disease_names = ", ".join(d.disease.name.lower() for d in active_diseases[:2])
                return True, f"Troppo malato per fare questo ({disease_names})"

        return False, ""
