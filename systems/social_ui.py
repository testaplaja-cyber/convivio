"""
Social Ecosystem UI Module.

Renders visual elements for the social system:
- Convivenza bars
- Faction colors
- Affinity indicators
- Archetype badges
"""

import pygame

from systems.social_system import ConvivenzaLevel, SocialSystem

# UI Colors
CONVIVENZA_COLORS = {
    ConvivenzaLevel.BELLIGERANT: (220, 50, 50),  # Red
    ConvivenzaLevel.UNCIVIL: (240, 120, 60),  # Orange
    ConvivenzaLevel.QUESTIONABLE: (240, 200, 80),  # Yellow
    ConvivenzaLevel.CIVIL: (180, 180, 180),  # Gray
    ConvivenzaLevel.PLEASANT: (120, 200, 120),  # Green
    ConvivenzaLevel.BROTHERHOOD: (80, 150, 240),  # Blue
}

FACTION_COLORS = [
    (255, 100, 100),  # Red
    (100, 200, 255),  # Blue
    (100, 255, 100),  # Green
    (255, 255, 100),  # Yellow
    (255, 100, 255),  # Magenta
    (100, 255, 255),  # Cyan
]


class SocialUI:
    """Renders social ecosystem UI elements."""

    def __init__(self, font: pygame.font.Font, small_font: pygame.font.Font | None = None):
        """Initialize Social UI renderer.

        Args:
            font: Main font for text rendering
            small_font: Optional smaller font for compact displays
        """
        self.font = font
        self.small_font = small_font or font
        self.panel_alpha = 220
        self.enabled = True

    def render_convivenza_panel(
        self,
        screen: pygame.Surface,
        social_system: SocialSystem,
        player_name: str,
        x: int,
        y: int,
        width: int = 280,
    ) -> int:
        """Render convivenza panel showing relationships.

        Args:
            screen: Pygame surface to render on
            social_system: Social system instance
            player_name: Name of the player character
            x: X position for panel
            y: Y position for panel
            width: Width of panel

        Returns:
            Height of rendered panel
        """
        if not self.enabled:
            return 0

        # Get player relationships
        relationships = []
        for edge in social_system.state.relationships.values():
            if edge.person_a_name == player_name:
                relationships.append((edge.person_b_name, edge))
            elif edge.person_b_name == player_name:
                relationships.append((edge.person_a_name, edge))

        if not relationships:
            return 0

        # Calculate panel height
        line_height = 28
        header_height = 35
        padding = 10
        panel_height = header_height + (len(relationships) * line_height) + padding

        # Draw panel background
        panel_rect = pygame.Rect(x, y, width, panel_height)
        panel_surface = pygame.Surface((width, panel_height))
        panel_surface.fill((30, 30, 40))
        panel_surface.set_alpha(self.panel_alpha)
        screen.blit(panel_surface, (x, y))
        pygame.draw.rect(screen, (150, 150, 160), panel_rect, 2)

        # Draw header
        header = self.font.render("Relazioni", True, (220, 220, 230))
        screen.blit(header, (x + 10, y + 8))

        # Draw relationships
        for i, (other_name, edge) in enumerate(relationships):
            rel_y = y + header_height + (i * line_height)

            # Name
            name_text = self.small_font.render(other_name, True, (200, 200, 210))
            screen.blit(name_text, (x + 10, rel_y + 2))

            # Convivenza bar
            bar_x = x + 120
            bar_y = rel_y + 4
            bar_width = 120
            bar_height = 18

            # Background bar
            pygame.draw.rect(screen, (60, 60, 70), (bar_x, bar_y, bar_width, bar_height))

            # Filled bar based on affinity
            fill_width = int((edge.affinity_score / 100.0) * bar_width)
            convivenza_color = CONVIVENZA_COLORS.get(edge.convivenza, (150, 150, 150))
            pygame.draw.rect(screen, convivenza_color, (bar_x, bar_y, fill_width, bar_height))

            # Border
            pygame.draw.rect(screen, (120, 120, 130), (bar_x, bar_y, bar_width, bar_height), 1)

            # Affinity score text
            score_text = self.small_font.render(
                f"{int(edge.affinity_score)}", True, (240, 240, 250)
            )
            screen.blit(score_text, (bar_x + bar_width + 8, rel_y + 2))

        return panel_height

    def render_archetype_badge(
        self,
        screen: pygame.Surface,
        archetype_name: str,
        x: int,
        y: int,
        width: int = 200,
    ) -> int:
        """Render archetype badge.

        Args:
            screen: Pygame surface to render on
            archetype_name: Name of archetype
            x: X position
            y: Y position
            width: Badge width

        Returns:
            Height of badge
        """
        if not self.enabled or not archetype_name:
            return 0

        height = 32
        badge_rect = pygame.Rect(x, y, width, height)

        # Background
        badge_surface = pygame.Surface((width, height))
        badge_surface.fill((50, 40, 60))
        badge_surface.set_alpha(self.panel_alpha)
        screen.blit(badge_surface, (x, y))

        # Border with archetype color
        pygame.draw.rect(screen, (180, 140, 200), badge_rect, 2)

        # Archetype name
        text = self.font.render(archetype_name, True, (220, 200, 240))
        text_rect = text.get_rect(center=(x + width // 2, y + height // 2))
        screen.blit(text, text_rect)

        return height

    def render_faction_indicator(
        self,
        screen: pygame.Surface,
        faction_name: str | None,
        faction_index: int,
        x: int,
        y: int,
        size: int = 24,
    ) -> None:
        """Render faction indicator circle.

        Args:
            screen: Pygame surface to render on
            faction_name: Name of faction (or None)
            faction_index: Index for color selection
            x: X position (center)
            y: Y position (center)
            size: Circle radius
        """
        if not self.enabled or not faction_name:
            return

        # Get faction color
        color = FACTION_COLORS[faction_index % len(FACTION_COLORS)]

        # Draw faction circle
        pygame.draw.circle(screen, color, (x, y), size)
        pygame.draw.circle(screen, (250, 250, 250), (x, y), size, 2)

        # Draw faction initial
        if faction_name:
            initial = faction_name[0].upper()
            initial_text = self.font.render(initial, True, (255, 255, 255))
            text_rect = initial_text.get_rect(center=(x, y))
            screen.blit(initial_text, text_rect)

    def render_learning_influence_indicator(
        self,
        screen: pygame.Surface,
        learning_influence: float,
        x: int,
        y: int,
        width: int = 150,
    ) -> int:
        """Render learning influence indicator.

        Args:
            screen: Pygame surface to render on
            learning_influence: Learning influence value (-1 to 1)
            x: X position
            y: Y position
            width: Indicator width

        Returns:
            Height of indicator
        """
        if not self.enabled or abs(learning_influence) < 0.01:
            return 0

        height = 24

        # Background
        bg_surface = pygame.Surface((width, height))
        bg_surface.fill((40, 40, 50))
        bg_surface.set_alpha(self.panel_alpha)
        screen.blit(bg_surface, (x, y))

        # Learning bar
        center_x = x + width // 2
        bar_width = int(abs(learning_influence) * (width // 2))

        if learning_influence > 0:
            # Positive learning (green, to right)
            color = (100, 220, 100)
            bar_rect = pygame.Rect(center_x, y + 2, bar_width, height - 4)
            label = f"Apprendi +{learning_influence:.2f}"
        else:
            # Negative learning (red, to left)
            color = (220, 100, 100)
            bar_rect = pygame.Rect(center_x - bar_width, y + 2, bar_width, height - 4)
            label = f"Rifiuti {learning_influence:.2f}"

        pygame.draw.rect(screen, color, bar_rect)

        # Border
        pygame.draw.rect(screen, (150, 150, 160), (x, y, width, height), 1)

        # Center line
        pygame.draw.line(screen, (200, 200, 210), (center_x, y), (center_x, y + height), 1)

        # Label
        label_text = self.small_font.render(label, True, (200, 200, 210))
        screen.blit(label_text, (x + 4, y + 4))

        return height

    def render_compact_social_hud(
        self,
        screen: pygame.Surface,
        social_system: SocialSystem,
        player_name: str,
        archetype_name: str,
        x: int,
        y: int,
        max_width: int = 300,
    ) -> int:
        """Render compact social HUD combining all elements.

        Args:
            screen: Pygame surface to render on
            social_system: Social system instance
            player_name: Name of player character
            archetype_name: Player's archetype
            x: X position
            y: Y position
            max_width: Maximum width for HUD

        Returns:
            Total height rendered
        """
        if not self.enabled:
            return 0

        total_height = 0
        current_y = y

        # 1. Archetype badge
        badge_height = self.render_archetype_badge(screen, archetype_name, x, current_y, max_width)
        current_y += badge_height + 6
        total_height += badge_height + 6

        # 2. Convivenza panel
        panel_height = self.render_convivenza_panel(
            screen, social_system, player_name, x, current_y, max_width
        )
        current_y += panel_height + 6
        total_height += panel_height + 6

        # 3. House conflict indicator
        if social_system.state.house_conflict_level > 20:
            conflict_text = f"Conflitto Casa: {int(social_system.state.house_conflict_level)}%"
            conflict_color = (
                (255, 100, 100) if social_system.state.house_conflict_level > 60 else (240, 180, 80)
            )
            text = self.small_font.render(conflict_text, True, conflict_color)
            screen.blit(text, (x + 10, current_y))
            total_height += 24

        return total_height

    def toggle(self) -> None:
        """Toggle UI visibility."""
        self.enabled = not self.enabled
