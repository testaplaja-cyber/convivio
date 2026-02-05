"""Persistence mixin for Game class."""

from __future__ import annotations

import logging
import random
from typing import TYPE_CHECKING

from config import DAYS, WEATHER_CHANGE_MAX_GAME_MIN, WEATHER_CHANGE_MIN_GAME_MIN
from models.food import FoodItem
from models.utils import fmt_time, load_save, save_state

if TYPE_CHECKING:
    from game_protocol import GameProtocol

    # Import SavePayload for precise typing during type-checking
    from main import SavePayload

logger = logging.getLogger(__name__)


class PersistenceMixin:
    """Save/load helpers for Game class.

    Note: Implementer (Game class) must conform to GameProtocol for proper typing.
    """

    def _load_persistent(self: GameProtocol) -> None:
        saved = load_save()
        self.rare.flags = dict(saved.get("rare", {}))

        w = saved.get("window", {})
        self.window.dirt = float(w.get("dirt", self.window.dirt))
        self.window.last_clean_day = int(w.get("last_clean_day", self.window.last_clean_day))
        self.window.wind_chain_active = bool(
            w.get("wind_chain_active", self.window.wind_chain_active)
        )
        self.window.wind_chain_step = int(w.get("wind_chain_step", self.window.wind_chain_step))
        self.window.wind_chain_start_game_min = float(
            w.get("wind_chain_start_game_min", self.window.wind_chain_start_game_min)
        )

        we = saved.get("weather", {})
        self.weather.kind = str(we.get("kind", self.weather.kind))
        self.weather.next_change_game_min = float(
            we.get(
                "next_change_game_min",
                self.time.minutes
                + random.uniform(WEATHER_CHANGE_MIN_GAME_MIN, WEATHER_CHANGE_MAX_GAME_MIN),
            )
        )

        fr = saved.get("fridge", {})
        items = []
        for it_dict in fr.get("items", []):
            try:
                fi = FoodItem(
                    name=str(it_dict["name"]),
                    nutrition=float(it_dict["nutrition"]),
                    created_game_min=float(it_dict["created_game_min"]),
                    base_quality=int(it_dict["base_quality"]),
                    source=str(it_dict.get("source", "fridge")),
                    stored_in_fridge=bool(it_dict.get("stored_in_fridge", True)),
                )
                # Restore owner metadata if present in save
                try:
                    owner = str(it_dict.get("owner", ""))
                    if owner:
                        try:
                            fi.owner = owner
                        except Exception as e:
                            logger.debug(
                                "Failed to restore owner for fridge item %s: %s",
                                it_dict.get("name"),
                                e,
                                exc_info=True,
                            )
                except Exception as e:
                    logger.debug(
                        "Error reading owner field for fridge item: %s — %s",
                        it_dict,
                        e,
                        exc_info=True,
                    )
                items.append(fi)
            except Exception as e:
                logger.debug(
                    "Failed to restore FoodItem from save entry %s: %s",
                    it_dict,
                    e,
                    exc_info=True,
                )
        self.fridge.items = items

        # Load lottery state
        lot = saved.get("lottery", {})
        self.lottery.total_spent = float(lot.get("total_spent", 0.0))
        self.lottery.total_won = float(lot.get("total_won", 0.0))
        self.lottery.last_draw_day = int(lot.get("last_draw_day", -1))
        self.lottery.last_draw_game_minutes = float(lot.get("last_draw_game_minutes", -1440.0))
        self.lottery.last_processed_draw_day = int(lot.get("last_processed_draw_day", -1))

        # Ripristina storico (con retrocompatibilità per vecchi salvataggi)
        for item in lot.get("winning_history", []):
            try:
                day = int(item[0])
                matches = int(item[1])
                winnings = float(item[2])
                # Se il salvataggio vecchio non ha i numeri giocati, usa lista vuota
                player_nums = list(item[3]) if len(item) > 3 else []
                self.lottery.winning_history.append((day, matches, winnings, player_nums))
            except (ValueError, IndexError, TypeError) as e:
                logger.debug(
                    "Skipping corrupted lottery history entry %s: %s",
                    item,
                    e,
                    exc_info=True,
                )

        # Ripristina frequenze
        for num_str, count in lot.get("number_frequency", {}).items():
            try:
                self.lottery.number_frequency[int(num_str)] = int(count)
            except (ValueError, TypeError) as e:
                logger.debug(
                    "Invalid lottery number_frequency entry %s:%s — %s",
                    num_str,
                    count,
                    e,
                    exc_info=True,
                )

        # Ripristina biglietti NPC e contatori sblocchi
        self.lottery.npc_tickets = []
        for t in lot.get("npc_tickets", []):
            try:
                owner = str(t.get("owner", ""))
                numbers = list(t.get("numbers", []))
                self.lottery.npc_tickets.append({"owner": owner, "numbers": numbers})
            except Exception as e:
                logger.debug("Failed to restore npc_ticket entry %s: %s", t, e, exc_info=True)
                # Append NPCTicket-compatible dict
                self.lottery.npc_tickets.append({"owner": owner, "numbers": numbers})

        self.lottery.tickets_by_person = {
            str(k): int(v) for k, v in lot.get("tickets_by_person", {}).items()
        }
        self.lottery.scratch_played_by_person = {
            str(k): int(v) for k, v in lot.get("scratch_played_by_person", {}).items()
        }
        self.lottery.dieci_played_by_person = {
            str(k): int(v) for k, v in lot.get("dieci_played_by_person", {}).items()
        }

        # Ripristina stato banca
        b = saved.get("bank", {})
        try:
            self.bank.saldo = float(b.get("saldo", self.bank.saldo))
            self.bank.ultimo_movimento = str(b.get("ultimo_movimento", self.bank.ultimo_movimento))
            self.bank.history = []
            for it in b.get("history", []):
                try:
                    t = str(it[0])
                    amt = float(it[1])
                    reason = str(it[2])
                    self.bank.history.append((t, amt, reason))
                except (ValueError, IndexError, TypeError) as e:
                    logger.debug(
                        "Skipping corrupted bank history entry %s: %s",
                        it,
                        e,
                        exc_info=True,
                    )
            if len(self.bank.history) > 10:
                self.bank.history = self.bank.history[-10:]
        except Exception as e:
            logger.debug("Failed to load bank state from slot: %s", e, exc_info=True)

        # Ripristina stato notizie
        n = saved.get("news", {})
        try:
            self.news.last_sports_check_day = int(n.get("last_sports_check_day", -1))
            self.news.milan_last_result = str(n.get("milan_last_result", "")) or None
            self.news.articles = []
            for it in n.get("articles", []):
                try:
                    headline = str(it[0])
                    category = str(it[1])
                    timestamp = float(it[2])
                    self.news.articles.append((headline, category, timestamp))
                except Exception as e:
                    logger.debug(
                        "Skipping corrupted news article entry %s: %s",
                        it,
                        e,
                        exc_info=True,
                    )
            if len(self.news.articles) > 10:
                self.news.articles = self.news.articles[-10:]
        except Exception as e:
            logger.debug("Failed to load news state from slot: %s", e, exc_info=True)

    def _save_persistent(self: GameProtocol) -> None:
        # Info to show in save slot menu
        day_name = DAYS[self.time.day]
        time_str = fmt_time(self.time.minutes)
        slot_info = f"{day_name} {time_str}"

        payload = {
            "slot_info": slot_info,
            "rare": self.rare.flags,
            "learned_recipes": list(self.learned_recipes),  # Save as list for JSON
            "favorite_team": self.fede.favorite_team,  # Salva squadra del cuore
            "window": {
                "dirt": self.window.dirt,
                "last_clean_day": self.window.last_clean_day,
                "wind_chain_active": self.window.wind_chain_active,
                "wind_chain_step": self.window.wind_chain_step,
                "wind_chain_start_game_min": self.window.wind_chain_start_game_min,
            },
            "weather": {
                "kind": self.weather.kind,
                "next_change_game_min": self.weather.next_change_game_min,
            },
            "fridge": {
                "items": [
                    {
                        "name": it.name,
                        "nutrition": it.nutrition,
                        "created_game_min": it.created_game_min,
                        "base_quality": it.base_quality,
                        "source": it.source,
                        "stored_in_fridge": it.stored_in_fridge,
                        "correct_storage": it.correct_storage,
                        "correct_ingredients": it.correct_ingredients,
                    }
                    for it in self.fridge.items
                ]
            },
            "pantry": {
                "items": [
                    {
                        "name": it.name,
                        "nutrition": it.nutrition,
                        "created_game_min": it.created_game_min,
                        "base_quality": it.base_quality,
                        "source": it.source,
                        "stored_in_fridge": it.stored_in_fridge,
                        "correct_storage": it.correct_storage,
                        "correct_ingredients": it.correct_ingredients,
                    }
                    for it in self.pantry.items
                ]
            },
            "lottery": {
                "total_spent": self.lottery.total_spent,
                "total_won": self.lottery.total_won,
                "last_draw_day": self.lottery.last_draw_day,
                "last_draw_game_minutes": self.lottery.last_draw_game_minutes,
                # Normalize entries to 4-tuples for save compatibility
                "winning_history": [
                    (d, m, w, pn if len(entry) == 4 else [])
                    for entry in self.lottery.winning_history
                    for (d, m, w, *rest) in [entry]
                    for pn in ([rest[0]] if rest else [[]])
                ],
                "number_frequency": {str(k): v for k, v in self.lottery.number_frequency.items()},
                "npc_tickets": [
                    {"owner": t.get("owner", ""), "numbers": t.get("numbers", [])}
                    for t in self.lottery.npc_tickets
                ],
                "tickets_by_person": self.lottery.tickets_by_person,
                "scratch_played_by_person": self.lottery.scratch_played_by_person,
                "dieci_played_by_person": self.lottery.dieci_played_by_person,
                "last_processed_draw_day": self.lottery.last_processed_draw_day,
            },
            "bank": {
                "saldo": self.bank.saldo,
                "ultimo_movimento": self.bank.ultimo_movimento,
                "history": [(t, a, r) for (t, a, r) in self.bank.history],
            },
            "news": {
                "last_sports_check_day": self.news.last_sports_check_day,
                "milan_last_result": self.news.milan_last_result or "",
                "articles": [(h, c, t) for (h, c, t) in self.news.articles],
            },
        }
        save_state(payload)

    def _load_from_slot_data(self: GameProtocol, saved: SavePayload) -> None:
        """Load game state from a save slot data dictionary"""
        # Load rare events
        r = saved.get("rare", {})
        self.rare.flags = dict(r)

        # Load learned recipes
        learned_list = saved.get("learned_recipes", [])
        self.learned_recipes = set(learned_list)

        # Load favorite team (if None, keep protagonist default)
        saved_team = saved.get("favorite_team")
        if saved_team is not None:
            self.fede.favorite_team = str(saved_team)

        # Load TV cooking show flag
        self.tv_cooking_show_today_shown = bool(saved.get("tv_cooking_show_today_shown", False))

        # Load window state
        w = saved.get("window", {})
        self.window.dirt = float(w.get("dirt", 0.0))
        self.window.last_clean_day = int(w.get("last_clean_day", -1))
        self.window.wind_chain_active = bool(w.get("wind_chain_active", False))
        self.window.wind_chain_step = int(w.get("wind_chain_step", 0))
        self.window.wind_chain_start_game_min = float(w.get("wind_chain_start_game_min", 0.0))

        # Load weather
        wea = saved.get("weather", {})
        self.weather.kind = str(wea.get("kind", "Soleggiato"))
        self.weather.next_change_game_min = float(wea.get("next_change_game_min", 360.0))

        # Load fridge
        items = []
        for it_dict in saved.get("fridge", {}).get("items", []):
            try:
                it = FoodItem(
                    name=str(it_dict.get("name", "")),
                    nutrition=float(it_dict.get("nutrition", 0.0)),
                    created_game_min=float(it_dict.get("created_game_min", 0.0)),
                    base_quality=int(it_dict.get("base_quality", 1)),
                    source=str(it_dict.get("source", "fridge")),
                    stored_in_fridge=bool(it_dict.get("stored_in_fridge", True)),
                )
                # Restore owner metadata if present in save
                owner = str(it_dict.get("owner", ""))
                if owner:
                    try:
                        it.owner = owner
                    except Exception as e:
                        logger.debug(
                            "Failed to restore owner for fridge item %s: %s",
                            it_dict.get("name"),
                            e,
                            exc_info=True,
                        )
                items.append(it)
            except Exception as e:
                logger.debug(
                    "Failed to restore FoodItem from slot entry %s: %s",
                    it_dict,
                    e,
                    exc_info=True,
                )
        self.fridge.items = items

        # Load pantry
        items = []
        for it_dict in saved.get("pantry", {}).get("items", []):
            try:
                it = FoodItem(
                    name=str(it_dict.get("name", "")),
                    nutrition=float(it_dict.get("nutrition", 0.0)),
                    created_game_min=float(it_dict.get("created_game_min", 0.0)),
                    base_quality=int(it_dict.get("base_quality", 1)),
                    source=str(it_dict.get("source", "pantry")),
                    stored_in_fridge=bool(it_dict.get("stored_in_fridge", False)),
                )
                # Restore owner metadata if present in save
                owner = str(it_dict.get("owner", ""))
                if owner:
                    try:
                        it.owner = owner
                    except Exception as e:
                        logger.debug(
                            "Failed to restore owner for pantry item %s: %s",
                            it_dict.get("name"),
                            e,
                            exc_info=True,
                        )
                items.append(it)
            except Exception as e:
                logger.debug(
                    "Failed to restore pantry FoodItem from slot entry %s: %s",
                    it_dict,
                    e,
                    exc_info=True,
                )
        self.pantry.items = items

        # Load lottery
        lot = saved.get("lottery", {})
        self.lottery.total_spent = float(lot.get("total_spent", 0.0))
        self.lottery.total_won = float(lot.get("total_won", 0.0))
        self.lottery.last_draw_day = int(lot.get("last_draw_day", -1))
        self.lottery.last_draw_game_minutes = float(lot.get("last_draw_game_minutes", -1440.0))
        self.lottery.winning_history = []
        for item in lot.get("winning_history", []):
            try:
                day = int(item[0])
                matches = int(item[1])
                winnings = float(item[2])
                player_nums = list(item[3]) if len(item) > 3 else []
                self.lottery.winning_history.append((day, matches, winnings, player_nums))
            except (ValueError, IndexError, TypeError) as e:
                logger.debug(
                    "Skipping corrupted lottery history entry %s: %s",
                    item,
                    e,
                    exc_info=True,
                )

        # Ripristina frequenze
        self.lottery.number_frequency = {}
        for num_str, count in lot.get("number_frequency", {}).items():
            try:
                self.lottery.number_frequency[int(num_str)] = int(count)
            except (ValueError, TypeError) as e:
                logger.debug(
                    "Invalid lottery number_frequency entry %s:%s — %s",
                    num_str,
                    count,
                    e,
                    exc_info=True,
                )

        self.lottery.npc_tickets = []
        for ticket_entry in lot.get("npc_tickets", []):
            try:
                owner = str(ticket_entry.get("owner", ""))
                numbers = list(ticket_entry.get("numbers", []))
                self.lottery.npc_tickets.append({"owner": owner, "numbers": numbers})
            except Exception as e:
                logger.debug(
                    "Failed to restore npc_ticket entry %s: %s",
                    ticket_entry,
                    e,
                    exc_info=True,
                )

        self.lottery.tickets_by_person = {
            str(k): int(v) for k, v in lot.get("tickets_by_person", {}).items()
        }
        self.lottery.scratch_played_by_person = {
            str(k): int(v) for k, v in lot.get("scratch_played_by_person", {}).items()
        }
        self.lottery.dieci_played_by_person = {
            str(k): int(v) for k, v in lot.get("dieci_played_by_person", {}).items()
        }
        self.lottery.last_processed_draw_day = int(lot.get("last_processed_draw_day", -1))

        # Load bank
        b = saved.get("bank", {})
        self.bank.saldo = float(b.get("saldo", self.bank.saldo))
        self.bank.ultimo_movimento = str(b.get("ultimo_movimento", self.bank.ultimo_movimento))
        self.bank.history = []
        for hist_entry in b.get("history", []):
            try:
                ts = str(hist_entry[0])
                amt = float(hist_entry[1])
                reason = str(hist_entry[2])
                self.bank.history.append((ts, amt, reason))
            except (ValueError, IndexError, TypeError) as e:
                logger.debug(
                    "Skipping corrupted bank history entry %s: %s",
                    hist_entry,
                    e,
                    exc_info=True,
                )
        if len(self.bank.history) > 10:
            self.bank.history = self.bank.history[-10:]

        # Load news
        n = saved.get("news", {})
        self.news.last_sports_check_day = int(n.get("last_sports_check_day", -1))
        self.news.milan_last_result = str(n.get("milan_last_result", "")) or None
        self.news.articles = []
        for article_entry in n.get("articles", []):
            try:
                headline = str(article_entry[0])
                category = str(article_entry[1])
                timestamp = float(article_entry[2])
                self.news.articles.append((headline, category, timestamp))
            except Exception as e:
                logger.debug(
                    "Skipping corrupted news article entry %s: %s",
                    article_entry,
                    e,
                    exc_info=True,
                )
        if len(self.news.articles) > 10:
            self.news.articles = self.news.articles[-10:]
