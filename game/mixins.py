"""Mixins to keep Game class lean and modular."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game_protocol import GameProtocol


class MenuAndSystemDelegatesMixin:
    """Delegates menu/news/system actions to their handlers.

    Note: Implementer (Game class) must conform to GameProtocol for proper typing.
    """

    def open_phone_inventory(self: GameProtocol):
        """Delega al menu_handler"""
        self.menu_handler.open_phone_inventory()

    def open_phone_bank(self: GameProtocol):
        """Delega al menu_handler"""
        self.menu_handler.open_phone_bank()

    def generate_news(self: GameProtocol) -> tuple[str, float]:
        """Delega al news_handler"""
        return self.news_handler.generate_news()

    def generate_sports_news(self: GameProtocol) -> tuple[str, float]:
        """Delega al news_handler"""
        return self.news_handler.generate_sports_news()

    def open_phone_news(self: GameProtocol):
        """Delega al news_handler"""
        self.news_handler.open_phone_news()

    def inspect_item(self: GameProtocol, idx: int):
        """Delega al menu_handler"""
        self.menu_handler.inspect_item(idx)

    def open_lottery_stats(self: GameProtocol):
        """Delega al menu_handler"""
        self.menu_handler.open_lottery_stats()

    def open_phone_saves(self: GameProtocol):
        """Delega al menu_handler"""
        self.menu_handler.open_phone_saves()

    def show_affari_tuoi_channel(self: GameProtocol) -> None:
        """Delega al menu_handler"""
        self.menu_handler.show_affari_tuoi_channel()

    def show_news_menu(self: GameProtocol):
        """Delega al menu_handler"""
        self.menu_handler.show_news_menu()

    def show_news_viewer(self: GameProtocol, news_type: str = "general"):
        """Delega al menu_handler"""
        self.menu_handler.show_news_viewer(news_type)

    def update_weather(self: GameProtocol) -> None:
        """Update weather conditions by delegating to weather system.

        Handles weather changes, transitions between states (sunny/cloudy/rain/etc.).
        """
        self.weather_system.update_weather()

    def update_window_dirt(self: GameProtocol, dt_game_minutes: float) -> None:
        """Update window dirt accumulation by delegating to house system.

        Args:
            dt_game_minutes: Time elapsed in game minutes.
        """
        self.house_system.update_window_dirt(dt_game_minutes)
