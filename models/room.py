"""Room system for navigable multi-room environments."""

from dataclasses import dataclass, field
from typing import Any

import pygame


@dataclass
class RoomExit:
    """Rappresenta un'uscita (porta/passaggio) da una stanza a un'altra."""

    direction: str  # "north", "south", "east", "west"
    target_room_id: str  # ID della stanza di destinazione
    exit_rect: pygame.Rect  # Area rettangolare dove il player tocca per uscire
    label: str = ""  # Etichetta visiva (es. "A Cucina", "A Camera")


@dataclass
class Room:
    """Rappresenta una singola stanza navigabile."""

    room_id: str  # Identificativo univoco (es. "kitchen_l2", "bedroom_l1")
    name: str  # Nome visualizzato (es. "Cucina", "Camera")
    level: int  # Livello di gioco (1-10)
    width: int  # Larghezza in pixels
    height: int  # Altezza in pixels
    exits: list[RoomExit] = field(default_factory=list)  # Uscite verso altre stanze
    npcs: list[str] = field(default_factory=list)  # Lista di NPC nomi presenti
    objects: list[dict[str, Any]] = field(default_factory=list)  # Oggetti (frigo, letto, tv, etc.)
    description: str = ""  # Descrizione testuale della stanza
    background_color: tuple = (40, 40, 40)  # Colore di sfondo RGB
    is_spawn: bool = False  # Se True, il player spawna qui all'inizio del livello

    def add_exit(
        self,
        direction: str,
        target_room_id: str,
        exit_rect: pygame.Rect,
        label: str = "",
    ) -> None:
        """Aggiunge un'uscita alla stanza."""
        exit_obj = RoomExit(
            direction=direction, target_room_id=target_room_id, exit_rect=exit_rect, label=label
        )
        self.exits.append(exit_obj)

    def add_npc(self, npc_name: str) -> None:
        """Aggiunge un NPC alla stanza."""
        if npc_name not in self.npcs:
            self.npcs.append(npc_name)

    def remove_npc(self, npc_name: str) -> None:
        """Rimuove un NPC dalla stanza."""
        if npc_name in self.npcs:
            self.npcs.remove(npc_name)

    def add_object(
        self,
        obj_id: str,
        rect: pygame.Rect,
        solid: bool = True,
        obj_type: str = "furniture",
    ) -> None:
        """Aggiunge un oggetto alla stanza."""
        obj = {
            "id": obj_id,
            "rect": rect,
            "solid": solid,
            "type": obj_type,
        }
        self.objects.append(obj)

    def get_object(self, obj_id: str) -> dict[str, Any] | None:
        """Ritorna un oggetto per ID."""
        for obj in self.objects:
            if obj["id"] == obj_id:
                return obj
        return None


class RoomManager:
    """Gestisce tutte le stanze del gioco."""

    def __init__(self) -> None:
        """Inizializza il manager delle stanze."""
        self.rooms: dict[str, Room] = {}
        self.current_room_id: str = "kitchen_l1"  # Default spawn
        self._setup_rooms()

    def _setup_rooms(self) -> None:
        """Crea tutte le stanze per ogni livello secondo la lore."""
        # LIVELLO 1: 1 stanza (Solo player + Gigi)
        self._setup_level_1()

        # LIVELLO 2: 2 stanze (+Sofia)
        self._setup_level_2()

        # LIVELLO 3: 3 stanze (standard layout) (+Federica)
        self._setup_level_3()

        # LIVELLO 4: 3 stanze (+Andrea) - Kitchen espansa
        self._setup_level_4()

        # LIVELLO 5: 5 stanze (2 stanze principali) (+Matteo)
        self._setup_level_5()

        # LIVELLO 6: 6 stanze (+Nadia)
        self._setup_level_6()

        # LIVELLO 7: 7 stanze (+Luca)
        self._setup_level_7()

        # LIVELLO 8: 8 stanze (+Elena)
        self._setup_level_8()

        # LIVELLO 9 (CONVENTO): 9 stanze, 3 rooms (+Marco, astinenza smartphone)
        self._setup_level_9()

        # LIVELLO 10 (VILLA): 10-12 stanze (+Viola, potere)
        self._setup_level_10()

    def _setup_level_1(self) -> None:
        """L1: 1 stanza singola (stanza con player + Gigi)."""
        room = Room(
            room_id="room_l1",
            name="Stanza Singola",
            level=1,
            width=1920,
            height=1080,
            description="Una stanza angusta in un grattacielo fatiscente. Gigi si nasconde qui.",
            is_spawn=True,
        )
        # Aggiungi NPC di partenza
        room.add_npc("Gigi")

        # Aggiungi oggetti essenziali
        room.add_object("letto", pygame.Rect(100, 100, 320, 110), solid=True)
        room.add_object("tavolo", pygame.Rect(500, 200, 200, 100), solid=True)
        room.add_object("finestra", pygame.Rect(700, 50, 300, 80), solid=False)

        self.rooms["room_l1"] = room

    def _setup_level_2(self) -> None:
        """L2: 2 stanze (+Sofia, spazio ristretto)."""
        # Stanza principale
        room_main = Room(
            room_id="main_l2",
            name="Stanza Principale",
            level=2,
            width=1920,
            height=1080,
            description="Spazio ristretto condiviso tra player e Sofia.",
            is_spawn=True,
        )
        room_main.add_npc("Gigi")
        room_main.add_npc("Sofia")
        room_main.add_object("letto_player", pygame.Rect(100, 100, 200, 100), solid=True)
        room_main.add_object("letto_sofia", pygame.Rect(350, 100, 200, 100), solid=True)
        room_main.add_object("tavolo", pygame.Rect(200, 300, 150, 100), solid=True)
        # Exit verso bagno
        room_main.add_exit(
            "north",
            "bathroom_l2",
            pygame.Rect(1700, 0, 220, 50),
            "A Bagno",
        )
        self.rooms["main_l2"] = room_main

        # Bagno condiviso
        room_bath = Room(
            room_id="bathroom_l2",
            name="Bagno",
            level=2,
            width=1920,
            height=1080,
            description="Bagno condiviso angusto.",
        )
        room_bath.add_object("doccia", pygame.Rect(100, 100, 100, 120), solid=True)
        room_bath.add_object("gabinetto", pygame.Rect(250, 100, 80, 100), solid=True)
        room_bath.add_object("lavandino", pygame.Rect(400, 100, 110, 80), solid=True)
        # Exit di ritorno
        room_bath.add_exit(
            "south",
            "main_l2",
            pygame.Rect(0, 1050, 220, 30),
            "Al Salotto",
        )
        self.rooms["bathroom_l2"] = room_bath

    def _setup_level_3(self) -> None:
        """L3: 3 stanze (standard layout, +Federica)."""
        # Cucina
        kitchen = Room(
            room_id="kitchen_l3",
            name="Cucina",
            level=3,
            width=1920,
            height=1080,
            description="Cucina efficiente di Federica.",
            is_spawn=True,
        )
        kitchen.add_npc("Federica")
        kitchen.add_object("frigo", pygame.Rect(100, 100, 100, 140), solid=True)
        kitchen.add_object("dispensa", pygame.Rect(220, 100, 100, 120), solid=True)
        kitchen.add_object("piano_cottura", pygame.Rect(100, 280, 100, 140), solid=True)
        kitchen.add_exit(
            "east",
            "living_l3",
            pygame.Rect(1880, 500, 40, 200),
            "Al Salotto",
        )
        self.rooms["kitchen_l3"] = kitchen

        # Salotto
        living = Room(
            room_id="living_l3",
            name="Salotto",
            level=3,
            width=1920,
            height=1080,
            description="Spazio comune per relax.",
        )
        living.add_object("tv", pygame.Rect(1700, 850, 200, 180), solid=False)
        living.add_object("divano", pygame.Rect(800, 700, 400, 200), solid=True)
        living.add_exit("west", "kitchen_l3", pygame.Rect(0, 500, 40, 200), "A Cucina")
        living.add_exit("east", "bedroom_l3", pygame.Rect(1880, 500, 40, 200), "A Camera")
        self.rooms["living_l3"] = living

        # Camera
        bedroom = Room(
            room_id="bedroom_l3",
            name="Camera",
            level=3,
            width=1920,
            height=1080,
            description="Camera da letto condivisa.",
        )
        bedroom.add_npc("Gigi")
        bedroom.add_object("letto", pygame.Rect(100, 100, 320, 110), solid=True)
        bedroom.add_object("finestra", pygame.Rect(700, 50, 300, 80), solid=False)
        bedroom.add_exit("west", "living_l3", pygame.Rect(0, 500, 40, 200), "Al Salotto")
        self.rooms["bedroom_l3"] = bedroom

    def _setup_level_4(self) -> None:
        """L4: 3 stanze (+Andrea, cucina espansa)."""
        # Cucina espansa (Andrea)
        kitchen = Room(
            room_id="kitchen_l4",
            name="Cucina Espansa",
            level=4,
            width=1920,
            height=1080,
            description="Cucina lussuosa con ricette rubate.",
            is_spawn=True,
        )
        kitchen.add_npc("Andrea")
        kitchen.add_object("frigo", pygame.Rect(100, 100, 120, 160), solid=True)
        kitchen.add_object("dispensa", pygame.Rect(250, 100, 120, 160), solid=True)
        kitchen.add_object("piano_cottura", pygame.Rect(100, 300, 120, 160), solid=True)
        kitchen.add_object("tavolo_cucina", pygame.Rect(600, 200, 300, 150), solid=True)
        kitchen.add_exit("east", "living_l4", pygame.Rect(1880, 500, 40, 200), "Al Salotto")
        self.rooms["kitchen_l4"] = kitchen

        # Salotto
        living = Room(
            room_id="living_l4",
            name="Salotto",
            level=4,
            width=1920,
            height=1080,
            description="Spazio comune.",
        )
        living.add_object("divano", pygame.Rect(600, 600, 400, 300), solid=True)
        living.add_object("tv", pygame.Rect(1600, 800, 250, 200), solid=False)
        living.add_exit("west", "kitchen_l4", pygame.Rect(0, 500, 40, 200), "A Cucina")
        living.add_exit("east", "bedroom_l4", pygame.Rect(1880, 500, 40, 200), "A Camera")
        self.rooms["living_l4"] = living

        # Camera
        bedroom = Room(
            room_id="bedroom_l4",
            name="Camera",
            level=4,
            width=1920,
            height=1080,
            description="Camera condivisa.",
        )
        bedroom.add_object("letto", pygame.Rect(100, 100, 320, 110), solid=True)
        bedroom.add_exit("west", "living_l4", pygame.Rect(0, 500, 40, 200), "Al Salotto")
        self.rooms["bedroom_l4"] = bedroom

    def _setup_level_5(self) -> None:
        """L5: 5 stanze (+Matteo, 2 stanze)."""
        # rooms_ids = ["kitchen_l5", "living_l5", "bedroom_l5", "bathroom_l5", "meditation_l5"]  # UNUSED
        # room_names = ["Cucina", "Salotto", "Camera", "Bagno", "Sala Meditazione"]  # UNUSED

        kitchen = Room("kitchen_l5", "Cucina", 5, 1920, 1080, is_spawn=True)
        kitchen.add_npc("Andrea")
        kitchen.add_exit("east", "living_l5", pygame.Rect(1880, 500, 40, 200), "Al Salotto")
        self.rooms["kitchen_l5"] = kitchen

        living = Room("living_l5", "Salotto", 5, 1920, 1080)
        living.add_npc("Matteo")
        living.add_exit("west", "kitchen_l5", pygame.Rect(0, 500, 40, 200), "A Cucina")
        living.add_exit("east", "bedroom_l5", pygame.Rect(1880, 500, 40, 200), "A Camera")
        living.add_exit("north", "bathroom_l5", pygame.Rect(960, 0, 100, 40), "A Bagno")
        self.rooms["living_l5"] = living

        bedroom = Room("bedroom_l5", "Camera", 5, 1920, 1080)
        bedroom.add_exit("west", "living_l5", pygame.Rect(0, 500, 40, 200), "Al Salotto")
        self.rooms["bedroom_l5"] = bedroom

        bathroom = Room("bathroom_l5", "Bagno", 5, 1920, 1080)
        bathroom.add_exit("south", "living_l5", pygame.Rect(960, 1050, 100, 30), "Al Salotto")
        self.rooms["bathroom_l5"] = bathroom

        meditation = Room("meditation_l5", "Sala Meditazione", 5, 1920, 1080)
        meditation.add_exit("south", "living_l5", pygame.Rect(960, 1050, 100, 30), "Al Salotto")
        self.rooms["meditation_l5"] = meditation

    def _setup_level_6(self) -> None:
        """L6: 6 stanze (+Nadia, spazi creativi)."""
        # Setup semplice - solo stanza principale con Nadia per ora
        kitchen = Room("kitchen_l6", "Cucina", 6, 1920, 1080, is_spawn=True)
        kitchen.add_npc("Nadia")
        self.rooms["kitchen_l6"] = kitchen

        for i in range(5):
            room = Room(f"room_{i}_l6", f"Spazio {i + 1}", 6, 1920, 1080)
            self.rooms[f"room_{i}_l6"] = room

    def _setup_level_7(self) -> None:
        """L7: 7 stanze (+Luca, territorialità)."""
        kitchen = Room("kitchen_l7", "Cucina", 7, 1920, 1080, is_spawn=True)
        kitchen.add_npc("Luca")
        self.rooms["kitchen_l7"] = kitchen

        for i in range(6):
            room = Room(f"room_{i}_l7", f"Territorio {i + 1}", 7, 1920, 1080)
            self.rooms[f"room_{i}_l7"] = room

    def _setup_level_8(self) -> None:
        """L8: 8 stanze (+Elena, igiene osservata)."""
        kitchen = Room("kitchen_l8", "Cucina Sterile", 8, 1920, 1080, is_spawn=True)
        kitchen.add_npc("Elena")
        self.rooms["kitchen_l8"] = kitchen

        for i in range(7):
            room = Room(f"room_{i}_l8", f"Zona Pulita {i + 1}", 8, 1920, 1080)
            self.rooms[f"room_{i}_l8"] = room

    def _setup_level_9(self) -> None:
        """L9 (CONVENTO): 9 stanze, 3 aree (+Marco, astinenza)."""
        # Area Refettorio
        refectory = Room(
            "refectory_l9",
            "Refettorio",
            9,
            1920,
            1080,
            description="Sala comune del convento. Astinenza tech qui.",
            is_spawn=True,
        )
        refectory.add_npc("Marco")
        self.rooms["refectory_l9"] = refectory

        # Area Dormitori
        for i in range(3):
            dorm = Room(f"dormitory_{i}_l9", f"Dormitorio {i + 1}", 9, 1920, 1080)
            self.rooms[f"dormitory_{i}_l9"] = dorm

        # Area Meditazione/Preghiera
        chapel = Room("chapel_l9", "Cappella", 9, 1920, 1080)
        self.rooms["chapel_l9"] = chapel

        # Stanze comuni
        for i in range(4):
            room = Room(f"room_{i}_l9", f"Stanza Comune {i + 1}", 9, 1920, 1080)
            self.rooms[f"room_{i}_l9"] = room

    def _setup_level_10(self) -> None:
        """L10 (VILLA): 12 stanze (+Viola, potere e alleanze)."""
        # Sala principale
        hall = Room(
            "hall_l10",
            "Sala Principale",
            10,
            1920,
            1080,
            description="Villa di Viola. Centro del potere.",
            is_spawn=True,
        )
        hall.add_npc("Viola")
        self.rooms["hall_l10"] = hall

        # 11 ulteriori stanze
        room_names = [
            "Ufficio",
            "Salotto",
            "Cucina",
            "Camera 1",
            "Camera 2",
            "Camera 3",
            "Bagno 1",
            "Bagno 2",
            "Giardino",
            "Terrazza",
            "Cantina",
        ]
        for i, name in enumerate(room_names):
            room = Room(f"room_{i}_l10", name, 10, 1920, 1080)
            self.rooms[f"room_{i}_l10"] = room

    def get_room(self, room_id: str) -> Room | None:
        """Ritorna una stanza per ID."""
        return self.rooms.get(room_id)

    def set_current_room(self, room_id: str) -> bool:
        """Cambia la stanza corrente."""
        if room_id in self.rooms:
            self.current_room_id = room_id
            return True
        return False

    def get_current_room(self) -> Room | None:
        """Ritorna la stanza corrente."""
        return self.get_room(self.current_room_id)

    def get_exit_to(self, target_room_id: str) -> RoomExit | None:
        """Ritorna l'uscita verso una stanza specifica dalla stanza corrente."""
        room = self.get_current_room()
        if not room:
            return None
        for exit_obj in room.exits:
            if exit_obj.target_room_id == target_room_id:
                return exit_obj
        return None

    def player_move_to_room(self, room_id: str) -> bool:
        """Muove il player in una nuova stanza se l'uscita esiste."""
        room = self.get_current_room()
        if not room:
            return False

        # Verifica che esista un'uscita verso questa stanza
        for exit_obj in room.exits:
            if exit_obj.target_room_id == room_id:
                return self.set_current_room(room_id)
        return False
