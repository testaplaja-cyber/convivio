"""Pharmacy system: medicines, effects, and purchase mechanics."""

from dataclasses import dataclass, field
from enum import Enum


class MedicineCategory(Enum):
    """Medicine categories based on disease type and symptoms."""

    ANTIBIOTICS = "Antibiotici"  # Fight bacterial infections
    ANTIHISTAMINES = "Antistaminici"  # Reduce allergic reactions
    ANTI_INFLAMMATORIES = "Antinfiammatori"  # Reduce inflammation & pain
    ANTIVIRALS = "Antivirali"  # Fight viral infections
    COUGH_SYRUPS = "Sciroppi"  # Suppress cough
    DECONGESTANTS = "Decongestionanti"  # Clear nasal passages
    ANTACIDS = "Antiacidi"  # Neutralize stomach acid
    ANTIEMETICS = "Antiemetici"  # Stop nausea/vomiting
    ANTIMOTILITY = "Antimotilità"  # Stop diarrhea
    PROBIOTICS = "Probiotici"  # Restore gut flora
    PAIN_RELIEVERS = "Antidolorifici"  # General pain relief
    FEVER_REDUCERS = "Antipiretici"  # Lower fever
    SLEEP_AIDS = "Sonniferi"  # Improve sleep
    MUSCLE_RELAXANTS = "Rilassanti Muscolari"  # Reduce muscle tension


@dataclass
class Medicine:
    """Represents a single medicine type.

    Attributes:
        name: Medicine name (e.g., "Tachipirina 500mg")
        category: MedicineCategory enum
        cost: Price in euros (float)
        efficacy: 0.0-1.0 effectiveness at reducing insoddisfazione
        duration_hours: How long effect lasts in game hours
        side_effects: List of potential side effects as strings
        requires_prescription: True if doctor's visit needed
        is_generic: True if cheaper alternative exists
    """

    name: str
    category: MedicineCategory
    cost: float
    efficacy: float  # 0.0 to 1.0, affects progression curve reduction
    duration_hours: float  # Game hours the medicine is active
    side_effects: list[str] = field(default_factory=list)
    requires_prescription: bool = False
    is_generic: bool = False

    def __post_init__(self) -> None:
        """Validate medicine attributes."""
        if not 0.0 <= self.efficacy <= 1.0:
            raise ValueError(f"Efficacy must be 0.0-1.0, got {self.efficacy}")
        if self.cost < 0.0:
            raise ValueError(f"Cost must be >= 0, got {self.cost}")
        if self.duration_hours <= 0.0:
            raise ValueError(f"Duration must be > 0, got {self.duration_hours}")


@dataclass
class MedicineStock:
    """Tracks medicine inventory and purchase history.

    Attributes:
        medicine: The Medicine being tracked
        quantity: Number of units in stock
        purchase_date: Game day when purchased (0-based)
        expiry_date: Game day when medicine expires
    """

    medicine: Medicine
    quantity: int = 0
    purchase_date: int = 0
    expiry_date: int = 365  # 1 year default


@dataclass
class Pharmacy:
    """Pharmacy system managing medicine inventory and purchases.

    Attributes:
        stock: Dictionary mapping medicine names to MedicineStock
        total_spent: Cumulative money spent on medicines (euros)
        medicines_used: List of (day, medicine_name) tuples for history
    """

    stock: dict[str, MedicineStock] = field(default_factory=dict)
    total_spent: float = 0.0
    medicines_used: list[tuple[int, str]] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Initialize pharmacy with standard medicine catalog."""
        self._initialize_catalog()

    def _initialize_catalog(self) -> None:
        """Create standard medicine catalog with realistic pricing."""
        medicines = [
            # Antibiotics
            Medicine(
                name="Amoxicillina 500mg",
                category=MedicineCategory.ANTIBIOTICS,
                cost=4.50,
                efficacy=0.85,
                duration_hours=8.0,
                requires_prescription=True,
            ),
            Medicine(
                name="Azitromicina 250mg",
                category=MedicineCategory.ANTIBIOTICS,
                cost=6.20,
                efficacy=0.80,
                duration_hours=12.0,
                requires_prescription=True,
            ),
            # Antihistamines
            Medicine(
                name="Cetirizina 10mg",
                category=MedicineCategory.ANTIHISTAMINES,
                cost=3.80,
                efficacy=0.75,
                duration_hours=24.0,
                side_effects=["sonnolenza"],
            ),
            Medicine(
                name="Loratadina 10mg",
                category=MedicineCategory.ANTIHISTAMINES,
                cost=4.50,
                efficacy=0.78,
                duration_hours=24.0,
                side_effects=["legger stanchezza"],
            ),
            # Anti-inflammatories
            Medicine(
                name="Ibuprofene 400mg",
                category=MedicineCategory.ANTI_INFLAMMATORIES,
                cost=2.50,
                efficacy=0.70,
                duration_hours=6.0,
                side_effects=["fastidio gastrico"],
            ),
            Medicine(
                name="Naprossene 500mg",
                category=MedicineCategory.ANTI_INFLAMMATORIES,
                cost=3.90,
                efficacy=0.75,
                duration_hours=8.0,
                requires_prescription=True,
                side_effects=["difficoltà gastrica"],
            ),
            # Antivirals
            Medicine(
                name="Oseltamivir (Tamiflu)",
                category=MedicineCategory.ANTIVIRALS,
                cost=15.00,
                efficacy=0.60,
                duration_hours=12.0,
                requires_prescription=True,
                side_effects=["nausea"],
            ),
            # Cough Syrups
            Medicine(
                name="Sciroppo alla Codeina",
                category=MedicineCategory.COUGH_SYRUPS,
                cost=5.50,
                efficacy=0.80,
                duration_hours=6.0,
                requires_prescription=True,
                side_effects=["capogiri"],
            ),
            Medicine(
                name="Sciroppo Semplice",
                category=MedicineCategory.COUGH_SYRUPS,
                cost=2.00,
                efficacy=0.50,
                duration_hours=4.0,
            ),
            # Decongestants
            Medicine(
                name="Oximetazolina Spray",
                category=MedicineCategory.DECONGESTANTS,
                cost=4.00,
                efficacy=0.80,
                duration_hours=8.0,
                side_effects=["rinascita congestione"],
            ),
            # Antacids
            Medicine(
                name="Ranitidina 150mg",
                category=MedicineCategory.ANTACIDS,
                cost=3.50,
                efficacy=0.70,
                duration_hours=12.0,
            ),
            Medicine(
                name="Magnesio Carbonato",
                category=MedicineCategory.ANTACIDS,
                cost=2.00,
                efficacy=0.60,
                duration_hours=4.0,
            ),
            # Antiemetics
            Medicine(
                name="Metoclopramide 10mg",
                category=MedicineCategory.ANTIEMETICS,
                cost=4.00,
                efficacy=0.75,
                duration_hours=8.0,
                requires_prescription=True,
            ),
            # Antimotility / Antidiarrheals
            Medicine(
                name="Loperamide 2mg",
                category=MedicineCategory.ANTIMOTILITY,
                cost=3.50,
                efficacy=0.70,
                duration_hours=6.0,
            ),
            # Probiotics
            Medicine(
                name="Lattoferrina + Probiotici",
                category=MedicineCategory.PROBIOTICS,
                cost=7.50,
                efficacy=0.65,
                duration_hours=24.0,
            ),
            # Pain Relievers (generic)
            Medicine(
                name="Paracetamolo 500mg",
                category=MedicineCategory.PAIN_RELIEVERS,
                cost=1.50,
                efficacy=0.65,
                duration_hours=5.0,
                is_generic=True,
            ),
            # Fever Reducers
            Medicine(
                name="Tachipirina 500mg",
                category=MedicineCategory.FEVER_REDUCERS,
                cost=2.00,
                efficacy=0.75,
                duration_hours=6.0,
            ),
            # Sleep Aids
            Medicine(
                name="Melatonina 5mg",
                category=MedicineCategory.SLEEP_AIDS,
                cost=8.00,
                efficacy=0.70,
                duration_hours=8.0,
            ),
            Medicine(
                name="Valeriana",
                category=MedicineCategory.SLEEP_AIDS,
                cost=3.50,
                efficacy=0.50,
                duration_hours=6.0,
            ),
            # Muscle Relaxants
            Medicine(
                name="Ciclobenzaprina 5mg",
                category=MedicineCategory.MUSCLE_RELAXANTS,
                cost=5.50,
                efficacy=0.75,
                duration_hours=8.0,
                requires_prescription=True,
                side_effects=["sonnolenza"],
            ),
        ]

        # Add each medicine to stock (initially empty)
        for med in medicines:
            self.stock[med.name] = MedicineStock(medicine=med, quantity=0)

    def purchase_medicine(
        self, medicine_name: str, quantity: int, game_day: int
    ) -> tuple[bool, str]:
        """Purchase medicine from pharmacy.

        Args:
            medicine_name: Name of medicine to purchase
            quantity: Number of units to buy
            game_day: Current game day

        Returns:
            (success: bool, message: str)
        """
        if medicine_name not in self.stock:
            return False, f"Medicina '{medicine_name}' non trovata in farmacia"

        if quantity <= 0:
            return False, "Quantità deve essere > 0"

        stock_entry = self.stock[medicine_name]
        cost = stock_entry.medicine.cost * quantity

        stock_entry.quantity += quantity
        stock_entry.purchase_date = game_day
        stock_entry.expiry_date = game_day + 365  # 1 year validity
        self.total_spent += cost

        return True, f"Acquistato {quantity}x {medicine_name} per €{cost:.2f}"

    def use_medicine(self, medicine_name: str, game_day: int) -> tuple[bool, Medicine | None]:
        """Use one unit of a medicine.

        Args:
            medicine_name: Name of medicine to use
            game_day: Current game day

        Returns:
            (success: bool, medicine: Optional[Medicine])
        """
        if medicine_name not in self.stock:
            return False, None

        stock_entry = self.stock[medicine_name]

        # Check expiry
        if game_day > stock_entry.expiry_date:
            stock_entry.quantity = 0
            return False, None

        if stock_entry.quantity <= 0:
            return False, None

        stock_entry.quantity -= 1
        self.medicines_used.append((game_day, medicine_name))
        return True, stock_entry.medicine

    def get_available_medicines(self) -> list[str]:
        """Get list of available (non-empty) medicines.

        Returns:
            List of medicine names with quantity > 0
        """
        return [name for name, stock in self.stock.items() if stock.quantity > 0]

    def get_medicine_by_category(self, category: MedicineCategory) -> list[Medicine]:
        """Get all medicines in a category.

        Args:
            category: MedicineCategory to filter by

        Returns:
            List of Medicine objects
        """
        return [
            stock.medicine for stock in self.stock.values() if stock.medicine.category == category
        ]

    def clear_expired(self, game_day: int) -> int:
        """Remove expired medicines from stock.

        Args:
            game_day: Current game day

        Returns:
            Number of units cleared
        """
        cleared = 0
        for stock_entry in self.stock.values():
            if game_day > stock_entry.expiry_date and stock_entry.quantity > 0:
                cleared += stock_entry.quantity
                stock_entry.quantity = 0
        return cleared
