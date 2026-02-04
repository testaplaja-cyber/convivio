"""Game progression meta: character and level definitions."""

from dataclasses import dataclass, field
import logging
import random

from models.archetypes import TRAITS, compute_archetype

logger = logging.getLogger(__name__)


@dataclass
class Character:
    """Definisce un personaggio/protagonista."""

    name: str
    age: int
    job: str
    personality_trait: str
    initial_money: float
    region: str = "Lombardia"  # Regione italiana di provenienza
    favorite_team: str | None = None
    asset_name: str = "federica_front"
    traits: list[str] = field(default_factory=list)
    milano: dict[str, int] = field(
        default_factory=lambda: {
            "M": 1,
            "I": 1,
            "L": 1,
            "A": 1,
            "N": 1,
            "O": 1,
        }
    )
    archetype: str = "Nessuno"

    def __post_init__(self) -> None:
        """Compute archetype and ensure MILANO keys exist."""
        for key in ("M", "I", "L", "A", "N", "O"):
            self.milano.setdefault(key, 1)
        # Attempt to load canonical traits/milano for named protagonists/roommates
        try:
            from models.traits_loader import load_traits_for

            traits, milano_vals, arche = load_traits_for(self.name)
            if traits:
                self.traits = traits
            if isinstance(milano_vals, dict):
                for k, v in milano_vals.items():
                    try:
                        self.milano[str(k)] = int(v)
                    except Exception as e:
                        logger.debug(
                            "Failed parsing milano value %s=%s for %s: %s",
                            k,
                            v,
                            self.name,
                            e,
                            exc_info=True,
                        )
            # compute archetype (loader may have returned a computed archetype)
            self.archetype = (
                arche
                if isinstance(arche, str) and arche
                else compute_archetype(self.traits, self.milano)
            )
        except Exception as e:
            # Fall back to local computation on any error
            logger.debug(
                "Error loading traits for %s, computing archetype locally: %s",
                self.name,
                e,
                exc_info=True,
            )
            self.archetype = compute_archetype(self.traits, self.milano)


@dataclass
class Level:
    """Definisce una struttura di un livello."""

    level_num: int
    protagonist: Character
    location_name: str
    location_description: str
    num_roommates: int
    roommates: list[Character] = field(default_factory=list)
    difficulty_multiplier: float = 1.0


# ============================================================================
# PROCEDURAL ROOMMATES
# ============================================================================


def _pick_random_traits(total_traits: int = 3) -> list[str]:
    """Pick random traits with 20% physical, 80% behavioral."""
    physical = [t for t, data in TRAITS.items() if data["category"] == "fisica"]
    behavioral = [t for t, data in TRAITS.items() if data["category"] == "comportamentale"]

    physical_count = 1 if random.random() < 0.2 else 0
    behavioral_count = max(0, total_traits - physical_count)

    picked = []
    if physical_count > 0:
        picked.extend(random.sample(physical, k=physical_count))
    if behavioral_count > 0:
        picked.extend(random.sample(behavioral, k=behavioral_count))

    return picked


def generate_random_roommate(
    name: str | None = None,
    region: str = "Lombardia",
    asset_name: str = "federica_front",
) -> Character:
    """Generate a random roommate with traits and MILANO stats."""
    if name is None:
        name = f"Coinquilino_{random.randint(1000, 9999)}"

    traits = _pick_random_traits(total_traits=3)
    milano = {key: random.randint(1, 10) for key in ("M", "I", "L", "A", "N", "O")}

    return Character(
        name=name,
        age=random.randint(19, 60),
        job="Coinquilino",
        personality_trait=", ".join(traits) if traits else "Neutrale",
        initial_money=0.0,
        region=region,
        asset_name=asset_name,
        traits=traits,
        milano=milano,
    )


def generate_random_roommates(count: int) -> list[Character]:
    """Generate a list of random roommates."""
    return [generate_random_roommate() for _ in range(count)]


# Protagonisti per ogni livello
PROTAGONIST_LEVEL_1 = Character(
    name="Gigi",
    age=34,
    job="Figlio di papà",
    personality_trait=(
        "Intollerante (odia tutti), solitario: irritazione +8 se in mezzo a persone non intime"
    ),
    initial_money=25000.0,
    region="Veneto",
    favorite_team=None,
    traits=["Intollerante", "Indipendente", "Loner"],
    milano={"M": 3, "I": 2, "L": 2, "A": 6, "N": 5, "O": 7},
)

PROTAGONIST_LEVEL_2 = Character(
    name="Sofia",
    age=25,
    job="Addetta Amministrativa",
    personality_trait="Meticolosa e responsabile",
    initial_money=12000.0,
    region="Toscana",
    favorite_team="inter",
    traits=["Meticoloso", "Responsabile"],
    milano={"M": 6, "I": 4, "L": 5, "A": 4, "N": 7, "O": 3},
)

PROTAGONIST_LEVEL_3 = Character(
    name="Federica",
    age=23,
    job="Consulente Marketing",
    personality_trait="Socievole ma stressata",
    initial_money=20000.0,
    region="Lombardia",
    favorite_team="milan",
    traits=["Meticoloso", "Responsabile", "Minimalist"],
    milano={"M": 8, "I": 5, "L": 7, "A": 4, "N": 8, "O": 3},
)

PROTAGONIST_LEVEL_4 = Character(
    name="Ludovica",
    age=31,
    job="Ludopatica",
    personality_trait="Gioca troppo, ma non lo ammette",
    initial_money=9000.0,
    region="Lazio",
    favorite_team="juventus",
    traits=["Parassita", "Rumoroso"],
    milano={"M": 2, "I": 3, "L": 2, "A": 5, "N": 4, "O": 8},
)

PROTAGONIST_LEVEL_5 = Character(
    name="Luca",
    age=38,
    job="Consulente Legale",
    personality_trait="Pacifista e affettuoso",
    initial_money=32000.0,
    region="Piemonte",
    favorite_team="inter",
    traits=["Pacifista", "Affettuosa"],
    milano={"M": 5, "I": 6, "L": 7, "A": 4, "N": 6, "O": 2},
)

PROTAGONIST_LEVEL_6 = Character(
    name="Marco",
    age=27,
    job="Imprenditore Tech",
    personality_trait="Territoriale e competitivo",
    initial_money=48000.0,
    region="Emilia-Romagna",
    favorite_team="milan",
    traits=["Territoriale", "Competitivo"],
    milano={"M": 6, "I": 4, "L": 4, "A": 7, "N": 7, "O": 6},
)

PROTAGONIST_LEVEL_7 = Character(
    name="Elena",
    age=35,
    job="Avvocato",
    personality_trait="Edonista e creativa",
    initial_money=55000.0,
    region="Campania",
    favorite_team="none",
    traits=["Edonista", "Creativa"],
    milano={"M": 4, "I": 6, "L": 5, "A": 6, "N": 3, "O": 5},
)

PROTAGONIST_LEVEL_8 = Character(
    name="Davide",
    age=33,
    job="Artista Visivo",
    personality_trait="Ribelle e tossico",
    initial_money=28000.0,
    region="Sicilia",
    favorite_team="inter",
    traits=["Ribelle", "Tossico"],
    milano={"M": 4, "I": 3, "L": 2, "A": 8, "N": 4, "O": 9},
)

PROTAGONIST_LEVEL_9 = Character(
    name="Chiara",
    age=31,
    job="Allenatrice Fitness",
    personality_trait="Salutista e responsabile",
    initial_money=38000.0,
    region="Marche",
    favorite_team="juventus",
    traits=["Salutista", "Responsabile"],
    milano={"M": 7, "I": 5, "L": 6, "A": 4, "N": 8, "O": 4},
)

PROTAGONIST_LEVEL_10 = Character(
    name="Roberto",
    age=52,
    job="Professore Universitario",
    personality_trait="Minimalist e saggio",
    initial_money=65000.0,
    region="Lazio",
    favorite_team="udinese",
    traits=["Minimalist", "Saggio"],
    milano={"M": 5, "I": 7, "L": 7, "A": 3, "N": 7, "O": 3},
)

# Coinquilini per ogni livello
ROOMMATES_LEVEL_1: list[Character] = []

ROOMMATES_LEVEL_2 = [
    Character(
        name="BenHi",
        age=26,
        job="Studente Informatica",
        personality_trait="Introverso ma curioso",
        initial_money=0,
        region="Friuli-Venezia Giulia",
        asset_name="BenHi_front",
    ),
]

ROOMMATES_LEVEL_3 = [
    Character(
        name="Giuseppe",
        age=68,
        job="Pensionato",
        personality_trait="Saggio e tranquillo",
        initial_money=0,
        region="Campania",
    ),
    Character(
        name="Lorenzo",
        age=21,
        job="Studente Fuori Sede",
        personality_trait="Disordinato ma simpatico",
        initial_money=0,
        region="Sicilia",
    ),
]

ROOMMATES_LEVEL_4 = [
    Character(
        name="Paolo",
        age=28,
        job="Corriere",
        personality_trait="Ludopatico e superstizioso",
        initial_money=0,
        region="Lombardia",
    ),
    Character(
        name="Mattia",
        age=32,
        job="Magazziniere",
        personality_trait="Ludopatico, gioca ogni giorno",
        initial_money=0,
        region="Piemonte",
    ),
    Character(
        name="Giangilberto Grave",
        age=41,
        job="Operaio",
        personality_trait="Ludopatico ossessivo",
        initial_money=0,
        region="Veneto",
    ),
]

ROOMMATES_LEVEL_5 = [
    Character(
        name="Anna",
        age=42,
        job="Madre Single",
        personality_trait="Affettuosa ma oberata",
        initial_money=0,
        region="Abruzzo",
    ),
    Character(
        name="Matteo",
        age=14,
        job="Studente Medie",
        personality_trait="Ribelle adolescente",
        initial_money=0,
        region="Abruzzo",
    ),
    Character(
        name="Thomas",
        age=30,
        job="Designer Interni",
        personality_trait="Hipster minimalista",
        initial_money=0,
        region="Liguria",
    ),
    Character(
        name="Nadia",
        age=28,
        job="Escort di lusso",
        personality_trait="Discreta ma misteriosa",
        initial_money=0,
        region="Puglia",
    ),
]

ROOMMATES_LEVEL_6 = [
    Character(
        name="Alex",
        age=25,
        job="Programmatore",
        personality_trait="Introverso tech-nerd",
        initial_money=0,
        region="Veneto",
    ),
    Character(
        name="Petra",
        age=29,
        job="Nomade Digitale",
        personality_trait="Sempre in viaggio",
        initial_money=0,
        region="Sardegna",
    ),
    Character(
        name="Vincenzo",
        age=45,
        job="Manager Pharma",
        personality_trait="Autoritario",
        initial_money=0,
        region="Piemonte",
    ),
    Character(
        name="Simone",
        age=34,
        job="Consulente Finanziario",
        personality_trait="Freddo calcolatore",
        initial_money=0,
        region="Lombardia",
    ),
    Character(
        name="Giulia",
        age=27,
        job="Odiatrice Seriale",
        personality_trait="Tossica e critica",
        initial_money=0,
        region="Toscana",
    ),
]

ROOMMATES_LEVEL_7 = [
    Character(
        name="Dr. Rossi",
        age=38,
        job="Medico Chirurgo",
        personality_trait="Meticoloso",
        initial_money=0,
        region="Emilia-Romagna",
    ),
    Character(
        name="Rosa",
        age=41,
        job="Farmacista",
        personality_trait="Attenta ai dettagli",
        initial_money=0,
        region="Marche",
    ),
    Character(
        name="Prof. Mariotti",
        age=52,
        job="Docente Università",
        personality_trait="Intellettuale",
        initial_money=0,
        region="Umbria",
    ),
    Character(
        name="Mara",
        age=31,
        job="Attivista Ambientale",
        personality_trait="Passionale",
        initial_money=0,
        region="Trentino-Alto Adige",
    ),
    Character(
        name="Andrea",
        age=28,
        job="Volontario ONG",
        personality_trait="Altruista",
        initial_money=0,
        region="Valle d'Aosta",
    ),
    Character(
        name="Sofia",
        age=35,
        job="Nutrizionista",
        personality_trait="Pedante salutista",
        initial_money=0,
        region="Basilicata",
    ),
]

ROOMMATES_LEVEL_8 = [
    Character(
        name="Tony",
        age=40,
        job="Spacciatore",
        personality_trait="Pericoloso ma affascinante",
        initial_money=0,
        region="Campania",
    ),
    Character(
        name="Marco M.",
        age=33,
        job="Ladro Professionista",
        personality_trait="Affabile ma sleale",
        initial_money=0,
        region="Sicilia",
    ),
    Character(
        name="Onorevole Gallo",
        age=58,
        job="Politico Corrotto",
        personality_trait="Falso cordiale",
        initial_money=0,
        region="Lazio",
    ),
    Character(
        name="Renato",
        age=50,
        job="Handyman Tuttofare",
        personality_trait="Saggio pratico",
        initial_money=0,
        region="Veneto",
    ),
    Character(
        name="Tenente Moretti",
        age=44,
        job="Carabiniere U.C.",
        personality_trait="Misterioso vigile",
        initial_money=0,
        region="Piemonte",
    ),
    Character(
        name="Silvana",
        age=47,
        job="Gatta Morta",
        personality_trait="Falsa ipocrita",
        initial_money=0,
        region="Puglia",
    ),
    Character(
        name="Bep",
        age=62,
        job="Alcolista Sociale",
        personality_trait="Amorevole ma ubriaco",
        initial_money=0,
        region="Friuli-Venezia Giulia",
    ),
]

ROOMMATES_LEVEL_9 = [
    Character(
        name="Padre Benedetto",
        age=70,
        job="Frate Cistercense",
        personality_trait="Mistico contemplativo",
        initial_money=0,
        region="Toscana",
    ),
    Character(
        name="Suor Margherita",
        age=65,
        job="Suora Benedettina",
        personality_trait="Pratica amorevole",
        initial_money=0,
        region="Umbria",
    ),
    Character(
        name="Eremita Paolo",
        age=75,
        job="Eremita",
        personality_trait="Solitario saggio",
        initial_money=0,
        region="Liguria",
    ),
    Character(
        name="Fratello Antonio",
        age=48,
        job="Monaco Lavoratore",
        personality_trait="Laborioso sereno",
        initial_money=0,
        region="Sardegna",
    ),
    Character(
        name="Pia",
        age=60,
        job="Diacono Laico",
        personality_trait="Spirituale devoto",
        initial_money=0,
        region="Molise",
    ),
    Character(
        name="Fra' Girolamo",
        age=82,
        job="Priore Anziano",
        personality_trait="Autorevole paternale",
        initial_money=0,
        region="Marche",
    ),
    Character(
        name="Sorella Caterina",
        age=58,
        job="Infermiera Religiosa",
        personality_trait="Misericordiosa",
        initial_money=0,
        region="Abruzzo",
    ),
    Character(
        name="Novizio Marco",
        age=22,
        job="Novizio Monastico",
        personality_trait="Cercatore spirituale",
        initial_money=0,
        region="Veneto",
    ),
]

ROOMMATES_LEVEL_10 = [
    Character(
        name="Federica",
        age=23,
        job="Consulente Marketing",
        personality_trait="Socievole",
        initial_money=0,
        region="Lombardia",
    ),
    Character(
        name="Giuseppe",
        age=68,
        job="Pensionato",
        personality_trait="Saggio",
        initial_money=0,
        region="Campania",
    ),
    Character(
        name="Lorenzo",
        age=21,
        job="Studente Fuori Sede",
        personality_trait="Disordinato",
        initial_money=0,
        region="Sicilia",
    ),
    Character(
        name="Chiara",
        age=23,
        job="Influencer",
        personality_trait="Narcisista",
        initial_money=0,
        region="Toscana",
    ),
    Character(
        name="Dr. Rossi",
        age=38,
        job="Medico",
        personality_trait="Meticoloso",
        initial_money=0,
        region="Emilia-Romagna",
    ),
    Character(
        name="Mara",
        age=31,
        job="Attivista",
        personality_trait="Passionale",
        initial_money=0,
    ),
    Character(
        name="Tony",
        age=40,
        job="Spacciatore",
        personality_trait="Affascinante",
        initial_money=0,
    ),
    Character(
        name="Padre Benedetto",
        age=70,
        job="Frate",
        personality_trait="Mistico",
        initial_money=0,
    ),
    Character(
        name="Alessandra",
        age=29,
        job="Produttrice TV",
        personality_trait="Host",
        initial_money=0,
    ),
]

# Lista dei 10 Livelli
LEVELS = [
    Level(
        level_num=1,
        protagonist=PROTAGONIST_LEVEL_1,
        location_name="Monolocale Corvetto",
        location_description="Milano sud: spazioso monolocale in zona operaia, tranquillo",
        num_roommates=0,
        roommates=ROOMMATES_LEVEL_1,
        difficulty_multiplier=0.8,
    ),
    Level(
        level_num=2,
        protagonist=PROTAGONIST_LEVEL_2,
        location_name="Bilocale Bovisa",
        location_description="Milano nord: bilocale in area universitaria, un po' rumorosa",
        num_roommates=1,
        roommates=ROOMMATES_LEVEL_2,
        difficulty_multiplier=1.0,
    ),
    Level(
        level_num=3,
        protagonist=PROTAGONIST_LEVEL_3,
        location_name="Trilocale Lambrate",
        location_description="Milano est: trilocale con storia, tre generazioni diverse",
        num_roommates=2,
        roommates=ROOMMATES_LEVEL_3,
        difficulty_multiplier=1.2,
    ),
    Level(
        level_num=4,
        protagonist=PROTAGONIST_LEVEL_4,
        location_name="Ringhiera Navigli",
        location_description=(
            "Milano centro: ringhiera dei ludopatici, cassa comune e schedine quotidiane"
        ),
        num_roommates=3,
        roommates=ROOMMATES_LEVEL_4,
        difficulty_multiplier=1.4,
    ),
    Level(
        level_num=5,
        protagonist=PROTAGONIST_LEVEL_5,
        location_name="Mansarda Porta Venezia",
        location_description="Milano est: mansarda elegante con carattere, famiglia mista",
        num_roommates=4,
        roommates=ROOMMATES_LEVEL_5,
        difficulty_multiplier=1.6,
    ),
    Level(
        level_num=6,
        protagonist=PROTAGONIST_LEVEL_6,
        location_name="Loft Isola",
        location_description="Milano nord: loft moderno e lussuoso, professionisti vari",
        num_roommates=5,
        roommates=ROOMMATES_LEVEL_6,
        difficulty_multiplier=1.8,
    ),
    Level(
        level_num=7,
        protagonist=PROTAGONIST_LEVEL_7,
        location_name="Appartamento Città Studi",
        location_description="Milano est: appartamento universitario, persone consapevoli e colte",
        num_roommates=6,
        roommates=ROOMMATES_LEVEL_7,
        difficulty_multiplier=2.0,
    ),
    Level(
        level_num=8,
        protagonist=PROTAGONIST_LEVEL_8,
        location_name="Palazzone San Siro",
        location_description="Milano ovest: grande palazzo popolare, microcosmo di conflitti",
        num_roommates=7,
        roommates=ROOMMATES_LEVEL_8,
        difficulty_multiplier=2.2,
    ),
    Level(
        level_num=9,
        protagonist=PROTAGONIST_LEVEL_9,
        location_name="Il Convento - Fuori Porta",
        location_description="Fuori Milano: monastero con comunità contemplativa e lavorativa",
        num_roommates=8,
        roommates=ROOMMATES_LEVEL_9,
        difficulty_multiplier=1.5,
    ),
    Level(
        level_num=10,
        protagonist=PROTAGONIST_LEVEL_10,
        location_name="Villa CityLife - Grande Fratello",
        location_description="Milano centro: villa lussuosa con cast misto di personaggi celebri",
        num_roommates=9,
        roommates=ROOMMATES_LEVEL_10,
        difficulty_multiplier=2.5,
    ),
]
