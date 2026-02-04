"""Hospital system: patient admission, treatment, recovery, and costs."""

from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.game_engine import GameEngine


class HospitalLevel(Enum):
    """Hospital treatment levels."""

    CLINIC = "Clinica"  # €100/day, severity 5.0-6.5
    HOSPITAL = "Ospedale"  # €250/day, severity 6.5-8.0
    ICU = "Terapia Intensiva"  # €500/day, severity >8.0


@dataclass
class PatientAdmission:
    """Record of a patient admission to hospital.

    Attributes:
        admission_day: Game day when admitted
        disease_name: Name of the disease causing admission
        severity: Disease severity at admission (0.0-10.0)
        level: HospitalLevel (Clinic, Hospital, or ICU)
        total_cost: Cumulative cost so far (€)
        discharge_day: Day discharged (None if still admitted)
        recovered: Whether fully recovered after discharge
    """

    admission_day: int
    disease_name: str
    severity: float
    level: HospitalLevel
    total_cost: float = 0.0
    discharge_day: int | None = None
    recovered: bool = False

    def is_admitted(self) -> bool:
        """Check if patient is currently admitted."""
        return self.discharge_day is None

    def days_admitted(self, current_day: int) -> int:
        """Calculate days admitted so far."""
        if self.discharge_day is not None:
            return self.discharge_day - self.admission_day
        return current_day - self.admission_day


@dataclass
class HospitalSystem:
    """Manages hospital admissions, treatment, recovery, and costs.

    Responsibilities:
    - Admit patients when disease severity >7.0
    - Manage treatment levels (Clinic, Hospital, ICU)
    - Charge daily costs (€100-€500)
    - Auto-discharge when patient recovers
    - Auto-discharge if insufficient funds (unpaid bill)
    - Track admission history and recovery

    Design:
    - Auto-admission when disease severity >7.0
    - Auto-discharge after 7+ days if recovered
    - Day-by-day cost tracking
    - Insufficient funds → unpaid bill → discharge
    """

    game: "GameEngine"
    admissions: list[PatientAdmission] = field(default_factory=list)
    current_patient: PatientAdmission | None = None

    @staticmethod
    def _get_hospital_level(severity: float) -> HospitalLevel:
        """Determine hospital level based on disease severity.

        Args:
            severity: Disease severity (0.0-10.0)

        Returns:
            HospitalLevel (CLINIC, HOSPITAL, or ICU)
        """
        if severity > 8.0:
            return HospitalLevel.ICU
        elif severity > 6.5:
            return HospitalLevel.HOSPITAL
        else:
            return HospitalLevel.CLINIC

    @staticmethod
    def _get_daily_cost(level: HospitalLevel) -> float:
        """Get daily treatment cost for hospital level.

        Args:
            level: HospitalLevel

        Returns:
            Daily cost in euros (€100, €250, or €500)
        """
        costs = {
            HospitalLevel.CLINIC: 100.0,
            HospitalLevel.HOSPITAL: 250.0,
            HospitalLevel.ICU: 500.0,
        }
        return costs[level]

    def attempt_admission(
        self, disease_name: str, severity: float, game_day: int
    ) -> tuple[bool, str]:
        """Attempt to admit patient if disease is severe enough.

        Auto-admission triggers when disease severity >7.0.

        Args:
            disease_name: Name of the disease
            severity: Disease severity (0.0-10.0)
            game_day: Current game day

        Returns:
            Tuple of (success: bool, message: str)
        """
        if severity <= 7.0:
            return False, "Malattia non grave abbastanza per il ricovero"

        if self.current_patient is not None and self.current_patient.is_admitted():
            return False, f"Già ricoverato per {self.current_patient.disease_name}"

        level = self._get_hospital_level(severity)
        admission = PatientAdmission(
            admission_day=game_day,
            disease_name=disease_name,
            severity=severity,
            level=level,
        )
        self.current_patient = admission
        self.admissions.append(admission)

        msg = f"🏥 Ricoverato in {level.value} per {disease_name} (gravità: {severity:.1f})"
        return True, msg

    def charge_daily_cost(self, game_day: int) -> tuple[bool, str]:
        """Charge daily hospital cost if patient is admitted.

        If insufficient funds, patient is discharged with unpaid bill.

        Args:
            game_day: Current game day

        Returns:
            Tuple of (success: bool, message: str)
            - success=True: Cost paid
            - success=False: Unpaid bill, patient discharged
        """
        if self.current_patient is None or not self.current_patient.is_admitted():
            return False, "Nessun paziente ricoverato"

        daily_cost = self._get_daily_cost(self.current_patient.level)

        # Try to pay
        if self.game.bank.spend(daily_cost, f"Ricovero {self.current_patient.level.value}"):
            self.current_patient.total_cost += daily_cost
            return True, f"💳 Pagato {daily_cost:.0f}€ per {self.current_patient.level.value}"
        else:
            # Insufficient funds → discharge with unpaid bill
            self.discharge_patient(game_day, reason="unpaid")
            return (
                False,
                f"❌ Fondi insufficienti! Dimesso con debito di {daily_cost:.0f}€",
            )

    def discharge_patient(self, game_day: int, reason: str = "recovered") -> tuple[bool, str]:
        """Discharge current patient from hospital.

        Args:
            game_day: Current game day
            reason: Discharge reason ("recovered", "unpaid", "manual")

        Returns:
            Tuple of (success: bool, message: str)
        """
        if self.current_patient is None or not self.current_patient.is_admitted():
            return False, "Nessun paziente ricoverato"

        patient = self.current_patient
        patient.discharge_day = game_day
        patient.recovered = reason == "recovered"

        reason_msg = {
            "recovered": f"✅ Guarito da {patient.disease_name}",
            "unpaid": f"⚠️ Dimesso per debito ({patient.total_cost:.0f}€)",
            "manual": "Dimesso manualmente",
        }

        msg = f"🏥 {reason_msg.get(reason, 'Dimesso')}"
        self.current_patient = None
        return True, msg

    def attempt_auto_discharge(self, game_day: int) -> tuple[bool, str]:
        """Auto-discharge patient if recovered enough (7+ days admitted).

        Recovery criteria:
        - Minimum 7 days in hospital
        - Disease should be resolved by HealthSystem
        - Supports quick recovery in ICU (5 days instead of 7)

        Args:
            game_day: Current game day

        Returns:
            Tuple of (discharged: bool, message: str)
        """
        if self.current_patient is None or not self.current_patient.is_admitted():
            return False, ""

        patient = self.current_patient
        days_admitted = patient.days_admitted(game_day)

        # ICU: faster recovery (5 days)
        min_days = 5 if patient.level == HospitalLevel.ICU else 7

        if days_admitted >= min_days:
            return self.discharge_patient(game_day, reason="recovered")

        return False, ""

    def get_hospital_status(self, game_day: int) -> dict:
        """Get current hospital status.

        Args:
            game_day: Current game day for calculations

        Returns:
            Dict with keys:
            - is_admitted: bool
            - patient_name: str (disease name)
            - level: str (HospitalLevel value)
            - days_admitted: int
            - total_cost: float
            - daily_cost: float
        """
        if self.current_patient is None:
            return {
                "is_admitted": False,
                "patient_name": "",
                "level": "",
                "days_admitted": 0,
                "total_cost": 0.0,
                "daily_cost": 0.0,
            }

        patient = self.current_patient
        daily_cost = self._get_daily_cost(patient.level)

        return {
            "is_admitted": patient.is_admitted(),
            "patient_name": patient.disease_name,
            "level": patient.level.value,
            "days_admitted": patient.days_admitted(game_day),
            "total_cost": patient.total_cost,
            "daily_cost": daily_cost,
        }

    def get_admission_history(self, game_day: int) -> list[dict]:
        """Get list of all past admissions.

        Args:
            game_day: Current game day for calculations

        Returns:
            List of dicts with admission details
        """
        history = []
        for admission in self.admissions:
            if not admission.is_admitted():
                history.append(
                    {
                        "disease": admission.disease_name,
                        "severity": admission.severity,
                        "level": admission.level.value,
                        "days": admission.days_admitted(game_day),
                        "cost": admission.total_cost,
                        "recovered": admission.recovered,
                    }
                )
        return history
