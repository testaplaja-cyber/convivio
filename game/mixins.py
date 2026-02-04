"""Mixins to keep Game class lean and modular."""

from __future__ import annotations


class MenuAndSystemDelegatesMixin:
    """Delegates menu/news/system actions to their handlers."""

    def open_phone_inventory(self):
        """Delega al menu_handler"""
        self.menu_handler.open_phone_inventory()

    def open_phone_bank(self):
        """Delega al menu_handler"""
        self.menu_handler.open_phone_bank()

    def generate_news(self) -> tuple[str, float]:
        """Delega al news_handler"""
        return self.news_handler.generate_news()

    def generate_sports_news(self) -> tuple[str, float]:
        """Delega al news_handler"""
        return self.news_handler.generate_sports_news()

    def open_phone_news(self):
        """Delega al news_handler"""
        self.news_handler.open_phone_news()

    def inspect_item(self, idx: int):
        """Delega al menu_handler"""
        self.menu_handler.inspect_item(idx)

    def open_lottery_stats(self):
        """Delega al menu_handler"""
        self.menu_handler.open_lottery_stats()

    def open_phone_saves(self):
        """Delega al menu_handler"""
        self.menu_handler.open_phone_saves()

    def show_affari_tuoi_channel(self) -> None:
        """Delega al menu_handler"""
        self.menu_handler.show_affari_tuoi_channel()

    def show_news_menu(self):
        """Delega al menu_handler"""
        self.menu_handler.show_news_menu()

    def show_news_viewer(self, news_type: str = "general"):
        """Delega al menu_handler"""
        self.menu_handler.show_news_viewer(news_type)

    def update_weather(self) -> None:
        """Update weather conditions by delegating to weather system.

        Handles weather changes, transitions between states (sunny/cloudy/rain/etc.).
        """
        self.weather_system.update_weather()

    def update_window_dirt(self, dt_game_minutes: float) -> None:
        """Update window dirt accumulation by delegating to house system.

        Args:
            dt_game_minutes: Time elapsed in game minutes.
        """
        self.house_system.update_window_dirt(dt_game_minutes)
