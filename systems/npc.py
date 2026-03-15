"""Sistema NPC per gestire movimento e rendering dei roommates."""

from dataclasses import dataclass, field
import logging
import random
from typing import TYPE_CHECKING, Any

import pygame

from config import DAILY_MEALS_REQUIRED, DAILY_SLEEP_REQUIRED_HOURS, REAL_SECONDS_PER_GAME_MINUTE
from data_food import DELIVERY_MENU
from models.intents import Intent, IntentType
from models.utils import clamp

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from game_protocol import GameProtocol
    from models.meta import Character


@dataclass
class NPCNeeds:
    """Bisogni di un NPC (simile a player Needs)."""

    meals_today: float = 2.0  # Pasti consumati oggi (inizia semi-sazio)
    sleep_today_hours: float = 6.0  # Ore dormite oggi (inizia riposato)
    hygiene_today: float = 1.0  # 1.0 = pulito, 0.0 = sporco
    bathroom_today: float = 1.0  # 1.0 = no urgenza, 0.0 = urgenza massima
    last_update_min: float = 0.0  # Ultimo aggiornamento in minuti di gioco
    frustrazione: float = 1.0

    def hunger_level(self) -> float:
        """0..1 dove 1.0 = sazio, 0.0 = affamato."""
        return clamp(self.meals_today / DAILY_MEALS_REQUIRED, 0.0, 1.0)

    def sleep_level(self) -> float:
        """0..1 dove 1.0 = riposato, 0.0 = esausto."""
        return clamp(self.sleep_today_hours / DAILY_SLEEP_REQUIRED_HOURS, 0.0, 1.0)

    def hygiene_level(self) -> float:
        """0..1 dove 1.0 = pulito, 0.0 = sporco."""
        return clamp(self.hygiene_today, 0.0, 1.0)

    def bathroom_level(self) -> float:
        """0..1 dove 1.0 = urgenza massima, 0.0 = nessuna urgenza."""
        return clamp(1.0 - self.bathroom_today, 0.0, 1.0)

    def add_frustrazione(self, amount: float) -> None:
        try:
            self.frustrazione = max(0.0, self.frustrazione + amount)
        except Exception as e:
            logger.exception("NPCNeeds.add_frustrazione fallback applied: %s", e, exc_info=True)
            self.frustrazione = max(0.0, float(getattr(self, "frustrazione", 0.0)) + amount)


@dataclass
class NPCState:
    """Stato runtime di un NPC (posizione, movimento, animazione, bisogni)."""

    character: "Character"
    x: float
    y: float
    facing: str = "front"  # front, back, left, right
    move_timer: float = 0.0
    move_duration: float = 0.0
    target_x: float = 0.0
    target_y: float = 0.0
    is_moving: bool = False
    frame_index: int = 0
    anim_timer: float = 0.0
    needs: NPCNeeds = field(default_factory=NPCNeeds)  # Bisogni dell'NPC
    current_action: str = "idle"  # idle, eating, sleeping, showering, bathroom
    talk_cooldown: float = 0.0  # Tempo prima che possa parlare di nuovo (in secondi reali)
    want_to_talk: bool = False  # Se vuole parlare con il player


class NPCSystem:
    """Gestisce movimento casuale e rendering degli NPC roommates."""

    COLLISION_RADIUS = (
        40  # Raggio collisione in pixel (aumentato per evitare sovrapposizione visiva)
    )

    def __init__(self, game: "GameProtocol") -> None:
        """Inizializza il sistema NPC.

        Args:
            game: Istanza di Game per accesso allo stato globale.
        """
        self.game = game
        self.npc_states: list[NPCState] = []
        self.sprites: dict[str, pygame.Surface] = {}

    def _check_collision(self, x: float, y: float, exclude_npc_id: int = -1) -> bool:
        """Check if position collides with player, other NPCs, or room objects.

        Args:
            x: X position to check
            y: Y position to check
            exclude_npc_id: NPC ID to exclude from check (-1 = check all)

        Returns:
            True if collision detected, False otherwise
        """
        # Create a bounding rect for the NPC at this position
        npc_rect = pygame.Rect(
            x - self.COLLISION_RADIUS,
            y - self.COLLISION_RADIUS,
            self.COLLISION_RADIUS * 2,
            self.COLLISION_RADIUS * 2,
        )

        # Check collision with player (Federica)
        if hasattr(self.game, "fede") and hasattr(self.game.fede, "body"):
            if self.game.fede.body is not None and npc_rect.colliderect(self.game.fede.body):
                return True

        # Check collision with other NPCs
        for i, npc in enumerate(self.npc_states):
            if i == exclude_npc_id:
                continue
            npc_other_rect = pygame.Rect(
                npc.x - self.COLLISION_RADIUS,
                npc.y - self.COLLISION_RADIUS,
                self.COLLISION_RADIUS * 2,
                self.COLLISION_RADIUS * 2,
            )
            if npc_rect.colliderect(npc_other_rect):
                return True

        # Check collision with room objects (frigo, tavolo, letto, etc.)
        objs = getattr(self.game, "objects", [])
        for obj in objs:
            # obj expected to be a mapping with 'solid' and 'rect'
            try:
                o: dict[str, Any] = obj  # conservative local typing
            except Exception:
                o = {}
            if o.get("solid"):
                rect = o.get("rect")
                if (
                    rect is not None
                    and isinstance(rect, pygame.Rect)
                    and npc_rect.colliderect(rect)
                ):
                    return True

        return False

    def initialize_npcs(self) -> None:
        """Inizializza gli NPC dal livello corrente in posizioni libere."""
        self.npc_states.clear()
        self.sprites.clear()

        if not hasattr(self.game, "roommates") or not self.game.roommates:
            return

        for roommate in self.game.roommates:
            # Skip protagonist (Federica) - già caricata in GameEngine
            if roommate.name == self.game.fede.name:
                continue

            # Trova posizione iniziale libera da collisioni
            x: float | None = None
            y: float | None = None
            room = getattr(self.game, "room", None)
            if not room:
                x, y = 250, 250  # Fallback
            else:
                # Spawn nei corridoi liberi (non nel tavolo centrale)
                # Corridoi: TOP area (y < 200), BOTTOM area (y > 400), LEFT edge, RIGHT edge
                spawn_zones = [
                    (room.left + 80, room.left + 300, room.top + 80, room.top + 200),  # TOP-LEFT
                    (room.right - 300, room.right - 80, room.top + 80, room.top + 200),  # TOP-RIGHT
                    (
                        room.left + 80,
                        room.left + 300,
                        room.bottom - 200,
                        room.bottom - 80,
                    ),  # BOTTOM-LEFT
                    (
                        room.right - 300,
                        room.right - 80,
                        room.bottom - 200,
                        room.bottom - 80,
                    ),  # BOTTOM-RIGHT
                    (
                        room.left + 80,
                        room.centerx - 150,
                        room.centery + 100,
                        room.centery + 200,
                    ),  # CORRIDOR-LEFT
                    (
                        room.centerx + 150,
                        room.right - 80,
                        room.centery + 100,
                        room.centery + 200,
                    ),  # CORRIDOR-RIGHT
                ]

                max_attempts = 20
                for _ in range(max_attempts):
                    zone = random.choice(spawn_zones)
                    x = random.randint(int(zone[0]), int(zone[1]))
                    y = random.randint(int(zone[2]), int(zone[3]))

                    # Verifica collisione
                    if not self._check_collision(x, y):
                        break

                # Se non trovi nulla, usa fallback
                if x is None or y is None:
                    x, y = room.left + 150, room.top + 150

            assert x is not None and y is not None

            npc = NPCState(
                character=roommate,
                x=float(x),
                y=float(y),
                facing=random.choice(["front", "back", "left", "right"]),
            )
            # Initialize move_timer with random value so NPCs don't all move at once
            npc.move_timer = random.uniform(0.5, 3.0)
            self.npc_states.append(npc)

            # Initialize relationship in social_system
            if hasattr(self.game, "social_system") and hasattr(self.game, "fede"):
                from models.archetypes import calculate_trait_compatibility
                from systems.social_system import SocialEdge

                # Create bidirectional relationship between player and NPC
                # Key format: "{person_a}:{person_b}" alphabetically sorted
                person_a = min(self.game.fede.name, roommate.name)
                person_b = max(self.game.fede.name, roommate.name)
                relationship_key = f"{person_a}:{person_b}"

                # Add relationship if doesn't exist
                if relationship_key not in self.game.social_system.state.relationships:
                    # Calculate initial affinity based on trait compatibility
                    base_affinity = 50.0  # Civil level (neutral)

                    # Get traits and archetypes
                    fede_traits = self.game.fede.traits
                    fede_archetype = self.game.fede.archetype
                    roommate_traits = roommate.traits
                    roommate_archetype = roommate.archetype

                    # Calculate compatibility modifier
                    compatibility_modifier = calculate_trait_compatibility(
                        traits_a=fede_traits,
                        traits_b=roommate_traits,
                        archetype_a=fede_archetype,
                        archetype_b=roommate_archetype,
                    )

                    # Apply modifier (clamp to 0-100 range)
                    initial_affinity = max(0.0, min(100.0, base_affinity + compatibility_modifier))

                    edge = SocialEdge(
                        person_a=person_a,
                        person_b=person_b,
                        affinity_score=initial_affinity,
                    )
                    self.game.social_system.state.relationships[relationship_key] = edge

            # Carica sprite per questo NPC
            self._load_npc_sprites(roommate)

    def _load_npc_sprites(self, character: "Character") -> None:
        """Carica le sprite per un personaggio.

        Args:
            character: Character con asset_name definito.
        """
        # Usa asset_name per determinare il base name (es: "BenHi_front" → "BenHi")
        base_name = (
            character.asset_name.rsplit("_", 1)[0]
            if "_" in character.asset_name
            else character.asset_name
        )

        for direction in ["front", "back", "left", "right"]:
            key = f"{base_name}_{direction}"
            try:
                # Use ResourceManager if available on game instance
                sheet = None
                if hasattr(self.game, "rm") and self.game.rm is not None:
                    sheet = self.game.rm.load_image(f"{key}.png", scale=0.12)

                if sheet is None:
                    # Prefer ResourceManager (already attempted). If it's not available,
                    # create a simple placeholder surface instead of doing legacy direct loads.
                    try:
                        if hasattr(self.game, "rm") and self.game.rm is not None:
                            sheet = self.game.rm.load_image(f"{key}.png", scale=0.12)
                    except Exception as e:
                        logger.exception(
                            "ResourceManager failed to load %s: %s", key, e, exc_info=True
                        )

                if sheet is not None:
                    self.sprites[key] = sheet
                    try:
                        sw, sh = sheet.get_size()
                        frame_width = sw // 16
                        frame_height = sh // 24
                        logger.info(
                            "Loaded NPC sprite %s (%dx%d) frame %dx%d",
                            key,
                            sw,
                            sh,
                            frame_width,
                            frame_height,
                        )
                    except Exception as e:
                        logger.debug(
                            "Loaded NPC sprite %s but failed to compute frame sizes: %s",
                            key,
                            e,
                            exc_info=True,
                        )
                else:
                    # Placeholder surface if asset missing or RM not available
                    logger.warning("Sprite not found for %s, using placeholder", key)
                    try:
                        placeholder = pygame.Surface((16, 16), pygame.SRCALPHA)
                        placeholder.fill((200, 100, 100, 180))
                    except Exception as e:
                        logger.debug(
                            "Failed creating placeholder surface for %s: %s", key, e, exc_info=True
                        )
                        placeholder = None
                    if placeholder is not None:
                        self.sprites[key] = placeholder
            except Exception as e:
                logger.exception("Unexpected error loading sprite %s: %s", key, e, exc_info=True)

    def _update_npc_needs(self, npc: NPCState, game_time_min: float) -> None:
        """Update NPC needs based on elapsed game time (called every game minute).

        Args:
            npc: NPC state to update
            game_time_min: Current game time in minutes
        """
        # Check if at least 1 game minute has passed
        if game_time_min - npc.needs.last_update_min < 1.0:
            return

        # Update last update time
        npc.needs.last_update_min = game_time_min

        # Decay needs (same rates as player)
        npc.needs.hygiene_today = max(0.0, npc.needs.hygiene_today - 0.002)  # Slow decay
        npc.needs.bathroom_today = max(0.0, npc.needs.bathroom_today - 0.01)  # Moderate decay

    def _decide_npc_action(self, npc: NPCState) -> str:
        """Decide what action NPC should take based on needs.

        Args:
            npc: NPC state to evaluate

        Returns:
            Action to take: "eat", "sleep", "shower", "bathroom", or "idle"
        """
        # Check urgent needs first (bathroom is most urgent)
        if npc.needs.bathroom_level() > 0.8:
            return "bathroom"

        # If hungry and sleepy, prefer ordering delivery over cooking
        if npc.needs.hunger_level() < 0.5 and npc.needs.sleep_level() < 0.5:
            return "order_delivery"
        # If somewhat hungry, occasionally order spesa (grocery) instead
        # This gives NPCs access to grocery deliveries like the player.
        if npc.needs.hunger_level() < 0.6 and random.random() < 0.15:
            return "order_spesa"
        if npc.needs.hunger_level() < 0.3:  # Very hungry
            return "eat"

        if npc.needs.hygiene_level() < 0.4:  # Very dirty
            return "shower"

        if npc.needs.sleep_level() < 0.3:  # Very tired
            return "sleep"

        # No urgent needs - stay idle or wander
        return "idle"

    def _get_object_position(self, object_id: str) -> tuple[int, int] | None:
        """Get center position of a game object by ID."""
        obj = next((o for o in self.game.objects if o["id"] == object_id), None)
        if obj:
            center: tuple[int, int] = obj["rect"].center
            return center
        return None

    def _execute_npc_action(self, npc: NPCState, npc_id: int) -> None:
        """Execute the current NPC action by moving toward target and completing it."""
        # Get target position based on action
        target_pos = None
        if npc.current_action == "eat":
            target_pos = self._get_object_position("frigo")
        elif npc.current_action == "bathroom":
            target_pos = self._get_object_position("gabinetto")
        elif npc.current_action == "shower":
            target_pos = self._get_object_position("doccia")
        elif npc.current_action == "sleep":
            target_pos = self._get_object_position("letto")

        if target_pos is None:
            # Some actions (like ordering) don't require moving to an object.
            # Handle order actions immediately without movement.
            if npc.current_action == "order_spesa":
                try:
                    common_items = [
                        "Latte Fresco",
                        "Pane",
                        "Pasta di semola",
                        "Uova (6)",
                        "Riso",
                        "Mele",
                        "Patate",
                        "Pomodori",
                        "Caffè Macinato",
                        "Acqua Minerale",
                    ]
                    cnt = random.randint(2, 4)
                    spesa_cart: list[tuple[str, int]] = []
                    picks = random.sample(common_items, k=min(cnt, len(common_items)))
                    for p in picks:
                        spesa_cart.append((p, 1))

                    owner = npc.character.name
                    if hasattr(self.game, "delivery_system"):
                        try:
                            self.game.delivery_system.start_spesa_delivery(
                                owner=owner, spesa_items=spesa_cart
                            )
                        except Exception as e:
                            logger.debug(
                                "start_spesa_delivery failed for %s: %s", owner, e, exc_info=True
                            )
                except Exception as e:
                    logger.debug("order_spesa processing failed: %s", e, exc_info=True)

                npc.current_action = "idle"
                return

            if npc.current_action == "order_delivery":
                # Request a delivery via the shared DeliverySystem (owner-tagged)
                choice = random.choice(DELIVERY_MENU)
                food, nutrition_default, hot_default = choice
                owner = npc.character.name
                try:
                    if hasattr(self.game, "delivery_system"):
                        self.game.delivery_system.start_delivery(food, owner=owner)
                except Exception as e:
                    logger.debug("start_delivery raised for %s: %s", owner, e, exc_info=True)

                npc.current_action = "idle"
                return

            # Object not found or idle state
            npc.current_action = "idle"
            return

        # If not yet moving to this target, start movement
        if not npc.is_moving or (npc.target_x != target_pos[0] or npc.target_y != target_pos[1]):
            npc.target_x = float(target_pos[0])
            npc.target_y = float(target_pos[1])
            npc.is_moving = True
            return

        # Check if NPC reached target
        dist = ((npc.x - target_pos[0]) ** 2 + (npc.y - target_pos[1]) ** 2) ** 0.5
        if dist < 50:  # Reached target (increased to account for collision radius)
            npc.is_moving = False
            npc.frame_index = 0

            # Execute action (spend time doing it)
            action_timer_key = f"action_timer_{npc.current_action}"
            if not hasattr(npc, action_timer_key):
                setattr(npc, action_timer_key, 3.0)  # 3 real seconds per action

            timer = getattr(npc, action_timer_key)
            timer -= 1.0 / 60.0  # Decrement by frame time (~16ms at 60 FPS)
            setattr(npc, action_timer_key, timer)

            if timer <= 0:
                # Action completed
                if npc.current_action == "eat":
                    # Consume some food from fridge if available
                    if hasattr(self.game, "fridge") and len(self.game.fridge.items) > 0:
                        item = self.game.fridge.items[0]
                        npc.needs.meals_today = clamp(
                            npc.needs.meals_today + item.nutrition * 0.5,
                            0.0,
                            DAILY_MEALS_REQUIRED,
                        )
                        self.game.fridge.items.pop(0)
                elif npc.current_action == "bathroom":
                    npc.needs.bathroom_today = 1.0  # Reset need
                elif npc.current_action == "shower":
                    npc.needs.hygiene_today = 1.0  # Reset need
                elif npc.current_action == "sleep":
                    # Sleep for incremental amount (1 second real = ~2 hours game)
                    npc.needs.sleep_today_hours = clamp(
                        npc.needs.sleep_today_hours + 0.5,
                        0.0,
                        DAILY_SLEEP_REQUIRED_HOURS,
                    )

                elif npc.current_action == "order_spesa":
                    # Build a small random cart and request spesa delivery via DeliverySystem
                    try:
                        common_items = [
                            "Latte Fresco",
                            "Pane",
                            "Pasta di semola",
                            "Uova (6)",
                            "Riso",
                            "Mele",
                            "Patate",
                            "Pomodori",
                            "Caffè Macinato",
                            "Acqua Minerale",
                        ]
                        cnt = random.randint(2, 4)
                        cart: list[tuple[str, int]] = []
                        picks = random.sample(common_items, k=min(cnt, len(common_items)))
                        for p in picks:
                            cart.append((p, 1))

                        owner = npc.character.name
                        if hasattr(self.game, "delivery_system"):
                            try:
                                self.game.delivery_system.start_spesa_delivery(
                                    owner=owner, spesa_items=cart
                                )
                            except Exception as e:
                                logger.debug(
                                    "start_spesa_delivery failed for %s: %s",
                                    owner,
                                    e,
                                    exc_info=True,
                                )
                    except Exception as e:
                        logger.debug("order_spesa processing failed: %s", e, exc_info=True)

                    npc.current_action = "idle"
                    setattr(npc, action_timer_key, 0)
                    return

                elif npc.current_action == "order_delivery":
                    # Request a delivery via the shared DeliverySystem (owner-tagged)
                    choice = random.choice(DELIVERY_MENU)
                    food, nutrition_default, hot_default = choice
                    owner = npc.character.name

                    try:
                        # started = False  # UNUSED
                        if hasattr(self.game, "delivery_system"):
                            self.game.delivery_system.start_delivery(food, owner=owner)
                        # If started, the delivery system will handle charging and arrival.
                        # If not started (insufficient funds or busy), do nothing special.
                    except Exception as e:
                        logger.debug("start_delivery failed for %s: %s", owner, e, exc_info=True)
                        # started = False  # UNUSED

                    # Reset action regardless; effects will be applied when delivery arrives
                    npc.current_action = "idle"
                    setattr(npc, action_timer_key, 0)
                    return

                # Reset and return to idle
                npc.current_action = "idle"
                setattr(npc, action_timer_key, 0)
                npc.current_action = "idle"
        else:
            # Move toward target
            dx = target_pos[0] - npc.x
            dy = target_pos[1] - npc.y
            distance = (dx * dx + dy * dy) ** 0.5
            if distance > 0:
                # Normalize and apply speed
                move_x = (dx / distance) * 2.0
                move_y = (dy / distance) * 2.0

                # Check collision before moving
                new_x = npc.x + move_x
                new_y = npc.y + move_y
                if not self._check_collision(new_x, new_y, exclude_npc_id=npc_id):
                    npc.x = new_x
                    npc.y = new_y
                    npc.is_moving = True

                    # Update facing direction
                    if abs(dx) > abs(dy):
                        npc.facing = "right" if dx > 0 else "left"
                    else:
                        npc.facing = "back" if dy < 0 else "front"
                else:
                    npc.is_moving = False

    def update(self, state: "GameProtocol", dt: float) -> list[Intent]:
        """Aggiorna movimento casuale degli NPC, emit NPC_MOVE Intent per cambiamenti.

        Args:
            state: Game state
            dt: Delta time in real seconds.

        Returns:
            List of Intent for NPC movements.
        """
        self.game = state  # Update reference
        # Convert dt (game minutes) to real seconds for NPC timing/movement
        dt_seconds = float(dt) * REAL_SECONDS_PER_GAME_MINUTE
        intents = []

        for npc_id, npc in enumerate(self.npc_states):
            # Update cooldown timer (seconds)
            if npc.talk_cooldown > 0:
                npc.talk_cooldown -= dt_seconds

            # Random chance to want to talk (1% per frame quando cooldown scaduto)
            if npc.talk_cooldown <= 0 and not npc.want_to_talk and random.random() < 0.01:
                npc.want_to_talk = True
                npc.talk_cooldown = random.uniform(30.0, 60.0)  # Cooldown 30-60 secondi

            # Update needs every game minute
            self._update_npc_needs(npc, state.time.minutes)

            # Small chance NPC plays a quick lottery ticket if they have money
            try:
                if hasattr(self.game, "lottery_handler") and random.random() < 0.001:
                    owner = npc.character.name
                    wallets = getattr(self.game, "person_wallets", {})
                    balance = wallets.get(owner, 0.0)
                    # If owner is player, check bank
                    if owner == getattr(self.game.fede, "name", None):
                        can_play = self.game.bank.saldo >= 3.0
                    else:
                        can_play = balance >= 3.0
                    if can_play:
                        # Buy one quick ticket
                        self.game.lottery_handler.buy_quick_ticket(owner, 1)
            except Exception as e:
                logger.exception(
                    "NPC quick lottery ticket purchase failed for %s: %s",
                    getattr(npc, "character", None),
                    e,
                    exc_info=True,
                )

            # Decide action based on needs
            desired_action = self._decide_npc_action(npc)
            if desired_action != "idle" and npc.current_action == "idle":
                # NPC wants to start a new action
                npc.current_action = desired_action

            # Small chance for opportunistic NPC to attempt stealing if trait allows
            try:
                # Check opportunism via milano or traits
                milano = getattr(npc.character, "milano", {}) or {}
                opportunismo = int(
                    milano.get(
                        "O",
                        getattr(getattr(npc.character, "milano_profile", None), "opportunismo", 0),
                    )
                )
                can_steal = opportunismo >= 7 or (
                    hasattr(npc.character, "traits") and "opportunista" in npc.character.traits
                )
                if can_steal and random.random() < 0.0008:
                    # Try to steal from pending deliveries or stored spesa
                    try:
                        if hasattr(self.game, "npc_attempt_steal"):
                            self.game.npc_attempt_steal(npc.character.name)
                    except Exception as e:
                        logger.exception(
                            "NPC attempt_steal failed for %s: %s",
                            npc.character.name,
                            e,
                            exc_info=True,
                        )
            except Exception as e:
                logger.exception(
                    "Error evaluating opportunistic steal for npc %s: %s",
                    getattr(npc, "character", None),
                    e,
                    exc_info=True,
                )

            # Execute current action (movement + completion)
            if npc.current_action != "idle":
                self._execute_npc_action(npc, npc_id)

                # Update animation while moving during actions
                if npc.is_moving:
                    npc.anim_timer += dt_seconds
                    if npc.anim_timer > 0.1:  # 10 FPS
                        npc.anim_timer = 0.0
                        npc.frame_index = (npc.frame_index + 1) % 8
                else:
                    npc.frame_index = 0

                # Skip random wandering while performing an action
                continue

            # Timer per decidere quando muoversi (seconds)
            npc.move_timer -= dt_seconds

            if npc.is_moving:
                # Muovi verso il target con velocità costante (meno "pattinamento")
                dx = npc.target_x - npc.x
                dy = npc.target_y - npc.y
                distance = (dx * dx + dy * dy) ** 0.5

                move_speed = 60.0  # px/sec
                step = move_speed * dt_seconds

                if distance <= step or distance == 0:
                    new_x = npc.target_x
                    new_y = npc.target_y
                else:
                    new_x = npc.x + (dx / distance) * step
                    new_y = npc.y + (dy / distance) * step

                # Check collision prima di muovere
                if not self._check_collision(new_x, new_y, exclude_npc_id=npc_id):
                    npc.x = new_x
                    npc.y = new_y
                else:
                    # Collisione rilevata - ferma movimento
                    npc.is_moving = False
                    npc.frame_index = 0
                    npc.move_timer = random.uniform(1.0, 2.0)
                    continue

                # Aggiorna animazione
                npc.anim_timer += dt_seconds
                if npc.anim_timer > 0.1:  # 10 FPS
                    npc.anim_timer = 0.0
                    npc.frame_index = (npc.frame_index + 1) % 8  # 8 frame di walk

                # Fine movimento
                if npc.x == npc.target_x and npc.y == npc.target_y:
                    npc.is_moving = False
                    npc.frame_index = 0
                    npc.move_timer = random.uniform(2.0, 5.0)  # Pausa prima del prossimo movimento

            elif npc.move_timer <= 0:
                # Inizia nuovo movimento casuale (entro i confini della stanza)
                max_attempts = 10
                room = getattr(self.game, "room", None)
                margin = 60
                for _ in range(max_attempts):
                    if room:
                        target_x = random.randint(room.left + margin, room.right - margin)
                        target_y = random.randint(room.top + margin, room.bottom - margin)
                    else:
                        target_x = random.randint(200, 550)
                        target_y = random.randint(200, 380)

                    if not self._check_collision(target_x, target_y, npc_id):
                        npc.target_x = target_x
                        npc.target_y = target_y
                        break
                else:
                    # Could not find valid position, stay put
                    npc.move_timer = random.uniform(1.0, 2.0)
                    continue

                npc.move_duration = random.uniform(1.5, 3.0)
                npc.move_timer = npc.move_duration
                npc.is_moving = True

                # Determina direzione facing dal movimento
                dx = npc.target_x - npc.x
                dy = npc.target_y - npc.y
                if abs(dx) > abs(dy):
                    npc.facing = "right" if dx > 0 else "left"
                else:
                    npc.facing = "front" if dy > 0 else "back"

                # Emit NPC_MOVE Intent quando inizia movimento
                intents.append(
                    Intent(
                        intent_type=IntentType.NPC_MOVE,
                        payload={
                            "npc_id": npc_id,
                            "target_x": npc.target_x,
                            "target_y": npc.target_y,
                            "facing": npc.facing,
                        },
                        source="system",
                        timestamp_game_min=(
                            self.game.time.minutes if hasattr(self.game, "time") else 0.0
                        ),
                    )
                )

        return intents

    # DEPRECATED: update_old() - Removed Phase 7M Cleanup
    # Use update(state, dt) instead

    def render(self, screen: pygame.Surface) -> None:
        """Renderizza gli NPC sullo schermo (intera spritesheet scalata come Federica).

        Args:
            screen: Superficie Pygame dove disegnare.
        """
        for npc in self.npc_states:
            base_name = (
                npc.character.asset_name.rsplit("_", 1)[0]
                if "_" in npc.character.asset_name
                else npc.character.asset_name
            )
            key = f"{base_name}_{npc.facing}"

            if key in self.sprites:
                sprite_sheet = self.sprites[key]

                # Renderizza l'intera spritesheet scalata (122×184px) come Federica
                # Il color key rimuove lo sfondo bianco
                sprite_pos = (int(npc.x), int(npc.y))
                screen.blit(sprite_sheet, sprite_pos)
            else:
                # Fallback: cerchio
                pygame.draw.circle(screen, (200, 100, 100), (int(npc.x), int(npc.y)), 20)

            # --- Nuvolette dei bisogni (piccole etichette sopra la testa) ---
            try:
                tags: list[str] = []
                if npc.needs.hunger_level() < 0.5:
                    tags.append("fame")
                if npc.needs.sleep_level() < 0.5:
                    tags.append("sonno")
                if npc.needs.bathroom_level() > 0.5:
                    tags.append("bagno")

                if tags:
                    font = pygame.font.SysFont(None, 16)
                    text = ", ".join(tags)
                    surf = font.render(text, True, (10, 10, 10))
                    pad = 6
                    bg_w = surf.get_width() + pad * 2
                    bg_h = surf.get_height() + pad
                    bx = int(npc.x) - bg_w // 2
                    by = int(npc.y) - 40
                    # Draw rounded rect background
                    pygame.draw.rect(screen, (255, 255, 255), (bx, by, bg_w, bg_h), border_radius=6)
                    pygame.draw.rect(screen, (0, 0, 0), (bx, by, bg_w, bg_h), 1, border_radius=6)
                    screen.blit(surf, (bx + pad, by + (pad // 2)))
            except Exception as e:
                logger.debug("Failed rendering NPC tags: %s", e, exc_info=True)
