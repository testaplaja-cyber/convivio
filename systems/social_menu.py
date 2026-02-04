"""Sistema di menu socializzazione per interazioni NPC."""

from dataclasses import dataclass
from enum import Enum

import pygame

from systems.social_system import ConvivenzaLevel


class SocialAction(Enum):
    """Azioni sociali disponibili, sbloccate progressivamente."""

    # Disponibile sempre (anche con NPC sconosciuti)
    GREET = "greet"  # Saluta

    # Sbloccata a QUESTIONABLE (25+)
    SMALL_TALK = "small_talk"  # Chiacchiera

    # Sbloccata a CIVIL (45+)
    ASK_HELP = "ask_help"  # Chiedi aiuto
    COMPLIMENT = "compliment"  # Complimento

    # Sbloccata a PLEASANT (65+)
    DEEP_TALK = "deep_talk"  # Conversazione profonda
    SHARE_MEAL = "share_meal"  # Condividi pasto

    # Sbloccata a BROTHERHOOD (85+)
    INVITE_FACTION = "invite_faction"  # Invita in fazione
    SHARE_RESOURCES = "share_resources"  # Condividi risorse


@dataclass
class SocialActionConfig:
    """Configurazione di un'azione sociale."""

    action: SocialAction
    label: str  # Testo mostrato nel menu
    min_convivenza: ConvivenzaLevel  # Livello minimo richiesto
    affinity_delta: float  # Cambio affinity (può essere negativo se fail)
    frustration_delta: float  # Cambio frustration
    description: str  # Descrizione tooltip
    success_dialogue: str  # Testo se successo
    fail_dialogue: str | None = None  # Testo se fallimento (opzionale)
    min_stat_required: dict[str, int] | None = None  # Stats minime (es. {"leadership": 5})


# Definizione di tutte le azioni sociali
SOCIAL_ACTIONS: dict[SocialAction, SocialActionConfig] = {
    # ===== GREET: Sempre disponibile =====
    SocialAction.GREET: SocialActionConfig(
        action=SocialAction.GREET,
        label="👋 Saluta",
        min_convivenza=ConvivenzaLevel.BELLIGERANT,  # Sempre disponibile
        affinity_delta=2.0,
        frustration_delta=0.0,
        description="Un saluto amichevole",
        success_dialogue="Ciao! Come va?",
    ),
    # ===== QUESTIONABLE (25+) =====
    SocialAction.SMALL_TALK: SocialActionConfig(
        action=SocialAction.SMALL_TALK,
        label="💬 Chiacchiera",
        min_convivenza=ConvivenzaLevel.QUESTIONABLE,
        affinity_delta=3.0,
        frustration_delta=-2.0,
        description="Conversazione leggera sul quotidiano",
        success_dialogue="Eh sì, anche oggi si tira avanti... Come vanno le cose?",
    ),
    # ===== CIVIL (45+) =====
    SocialAction.ASK_HELP: SocialActionConfig(
        action=SocialAction.ASK_HELP,
        label="🤝 Chiedi aiuto",
        min_convivenza=ConvivenzaLevel.CIVIL,
        affinity_delta=4.0,
        frustration_delta=-3.0,
        description="Chiedi un piccolo favore",
        success_dialogue="Certo, ti do una mano volentieri!",
        fail_dialogue="Scusa, ora non posso...",
    ),
    SocialAction.COMPLIMENT: SocialActionConfig(
        action=SocialAction.COMPLIMENT,
        label="⭐ Complimento",
        min_convivenza=ConvivenzaLevel.CIVIL,
        affinity_delta=5.0,
        frustration_delta=-2.0,
        description="Fai un complimento sincero",
        success_dialogue="Wow, grazie! Mi hai fatto sorridere.",
        fail_dialogue="Ehm... grazie, suppongo.",
        min_stat_required={"intuito": 3},  # Serve intuito per essere genuino
    ),
    # ===== PLEASANT (65+) =====
    SocialAction.DEEP_TALK: SocialActionConfig(
        action=SocialAction.DEEP_TALK,
        label="🗣️ Conversazione profonda",
        min_convivenza=ConvivenzaLevel.PLEASANT,
        affinity_delta=8.0,
        frustration_delta=-5.0,
        description="Parla di cose che contano davvero",
        success_dialogue="Sai, è bello parlare con qualcuno che capisce...",
        fail_dialogue="Preferisco non parlarne adesso.",
        min_stat_required={"intuito": 5},
    ),
    SocialAction.SHARE_MEAL: SocialActionConfig(
        action=SocialAction.SHARE_MEAL,
        label="🍽️ Condividi pasto",
        min_convivenza=ConvivenzaLevel.PLEASANT,
        affinity_delta=10.0,
        frustration_delta=-8.0,
        description="Offri di mangiare insieme",
        success_dialogue="Che bella idea! Mangiare insieme è sempre meglio.",
    ),
    # ===== BROTHERHOOD (85+) =====
    SocialAction.INVITE_FACTION: SocialActionConfig(
        action=SocialAction.INVITE_FACTION,
        label="🤝 Invita in fazione",
        min_convivenza=ConvivenzaLevel.BROTHERHOOD,
        affinity_delta=15.0,
        frustration_delta=-10.0,
        description="Proponi di formare un gruppo",
        success_dialogue="Sarebbe fantastico essere una squadra vera!",
        fail_dialogue="Apprezzo, ma preferisco restare indipendente.",
        min_stat_required={"leadership": 6},
    ),
    SocialAction.SHARE_RESOURCES: SocialActionConfig(
        action=SocialAction.SHARE_RESOURCES,
        label="🎁 Condividi risorse",
        min_convivenza=ConvivenzaLevel.BROTHERHOOD,
        affinity_delta=12.0,
        frustration_delta=-6.0,
        description="Offri denaro o cibo",
        success_dialogue="Sei incredibile, grazie di cuore!",
    ),
}


class SocialMenu:
    """Menu di interazione sociale con NPC."""

    def __init__(self, font: pygame.font.Font):
        """Initialize social menu.

        Args:
            font: Font for menu rendering
        """
        self.font = font
        self.is_open = False
        self.target_npc_name: str | None = None
        self.selected_index = 0
        self.available_actions: list[SocialActionConfig] = []
        self.menu_alpha = 0.0  # Fade in/out
        self.target_alpha = 0.0

    def open(
        self,
        npc_name: str,
        convivenza_level: ConvivenzaLevel,
        player_stats: dict[str, int],
    ) -> None:
        """Apre il menu per un NPC specifico.

        Args:
            npc_name: Nome dell'NPC target
            convivenza_level: Livello convivenza attuale
            player_stats: Stats del player per check requisiti
        """
        self.is_open = True
        self.target_npc_name = npc_name
        self.selected_index = 0
        self.target_alpha = 240

        # Filtra azioni disponibili base convivenza + stats
        self.available_actions = []
        for action_config in SOCIAL_ACTIONS.values():
            # Check convivenza level
            if convivenza_level.value < action_config.min_convivenza.value:
                continue

            # Check stats requirement (se presente)
            if action_config.min_stat_required:
                stats_ok = all(
                    player_stats.get(stat, 0) >= min_val
                    for stat, min_val in action_config.min_stat_required.items()
                )
                if not stats_ok:
                    continue

            self.available_actions.append(action_config)

    def close(self) -> None:
        """Chiude il menu."""
        self.target_alpha = 0
        self.selected_index = 0

    def update(self, dt: float) -> None:
        """Aggiorna animazione fade.

        Args:
            dt: Delta time
        """
        # Fade in/out
        if self.menu_alpha < self.target_alpha:
            self.menu_alpha = min(self.target_alpha, self.menu_alpha + 800 * dt)
        elif self.menu_alpha > self.target_alpha:
            self.menu_alpha = max(self.target_alpha, self.menu_alpha - 800 * dt)

        # Chiudi definitivamente quando alpha = 0
        if self.target_alpha == 0 and self.menu_alpha == 0:
            self.is_open = False
            self.target_npc_name = None
            self.available_actions = []

    def handle_input(self, event: pygame.event.Event) -> SocialActionConfig | None:
        """Gestisce input utente.

        Args:
            event: Pygame event

        Returns:
            SocialActionConfig se azione selezionata, None altrimenti
        """
        if not self.is_open or not self.available_actions:
            return None

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.close()
                return None

            elif event.key in (pygame.K_UP, pygame.K_w):
                self.selected_index = (self.selected_index - 1) % len(self.available_actions)

            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_index = (self.selected_index + 1) % len(self.available_actions)

            elif event.key in (pygame.K_RETURN, pygame.K_e):
                # Azione selezionata
                selected_action = self.available_actions[self.selected_index]
                self.close()
                return selected_action

        return None

    def render(self, screen: pygame.Surface, screen_width: int, screen_height: int) -> None:
        """Renderizza il menu.

        Args:
            screen: Surface su cui renderizzare
            screen_width: Larghezza schermo
            screen_height: Altezza schermo
        """
        if not self.is_open or self.menu_alpha == 0:
            return

        # Dimensioni menu
        menu_width = 400
        menu_height = 80 + len(self.available_actions) * 40
        menu_x = (screen_width - menu_width) // 2
        menu_y = (screen_height - menu_height) // 2

        # Background con alpha
        menu_bg = pygame.Surface((menu_width, menu_height))
        menu_bg.fill((30, 30, 35))
        menu_bg.set_alpha(int(self.menu_alpha))
        screen.blit(menu_bg, (menu_x, menu_y))

        # Border
        border_color = (100, 150, 200)
        pygame.draw.rect(
            screen,
            border_color,
            (menu_x, menu_y, menu_width, menu_height),
            3,
        )

        # Title
        title_text = self.font.render(
            f"💬 Socializza con {self.target_npc_name}",
            True,
            (255, 255, 255),
        )
        title_text.set_alpha(int(self.menu_alpha))
        title_rect = title_text.get_rect(center=(menu_x + menu_width // 2, menu_y + 25))
        screen.blit(title_text, title_rect)

        # Separator
        pygame.draw.line(
            screen,
            border_color,
            (menu_x + 10, menu_y + 50),
            (menu_x + menu_width - 10, menu_y + 50),
            2,
        )

        # Opzioni
        for i, action_config in enumerate(self.available_actions):
            y_pos = menu_y + 70 + i * 40
            is_selected = i == self.selected_index

            # Highlight selection
            if is_selected:
                # highlight_rect = pygame.Rect(menu_x + 10, y_pos - 5, menu_width - 20, 35)  # UNUSED
                highlight_surface = pygame.Surface((menu_width - 20, 35))
                highlight_surface.fill((60, 100, 140))
                highlight_surface.set_alpha(int(self.menu_alpha * 0.5))
                screen.blit(highlight_surface, (menu_x + 10, y_pos - 5))

            # Action text
            color = (255, 255, 150) if is_selected else (200, 200, 200)
            action_text = self.font.render(action_config.label, True, color)
            action_text.set_alpha(int(self.menu_alpha))
            screen.blit(action_text, (menu_x + 20, y_pos))

            # Affinity delta indicator
            delta_color = (100, 255, 100) if action_config.affinity_delta > 0 else (255, 100, 100)
            delta_text = self.font.render(
                (
                    f"+{int(action_config.affinity_delta)}"
                    if action_config.affinity_delta > 0
                    else f"{int(action_config.affinity_delta)}"
                ),
                True,
                delta_color,
            )
            delta_text.set_alpha(int(self.menu_alpha))
            screen.blit(delta_text, (menu_x + menu_width - 70, y_pos))

        # Footer instructions
        footer_text = self.font.render(
            "↑↓ Seleziona | ENTER/E Conferma | ESC Annulla",
            True,
            (150, 150, 150),
        )
        footer_text.set_alpha(int(self.menu_alpha))
        footer_rect = footer_text.get_rect(
            center=(menu_x + menu_width // 2, menu_y + menu_height - 20)
        )
        screen.blit(footer_text, footer_rect)
