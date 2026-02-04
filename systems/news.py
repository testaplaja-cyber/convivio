# =========================================================
# NEWS SYSTEM - Gestione notizie giornaliere
# =========================================================

from dataclasses import dataclass
import random

from data_news import (
    GENERAL_NEWS,
    MOOD_EFFECTS,
    SPORTS_NEWS_GENERAL,
    SPORTS_NEWS_INTER,
    SPORTS_NEWS_JUVENTUS,
    SPORTS_NEWS_MILAN,
    SPORTS_NEWS_UDINESE,
)


@dataclass
class NewsArticle:
    """Singola notizia"""

    id: str  # Univoco
    text: str
    category: str  # very_positive, positive, neutral, negative, very_negative
    news_type: str  # "general" o "sports"
    team: str | None = None  # milan, inter, juventus, udinese, general per sports
    seen: bool = False  # Vista dal giocatore
    shown_today: bool = False  # Mostrata oggi


class NewsSystem:
    """Gestisce pool di notizie, selezione giornaliera, fasce orarie"""

    def __init__(self) -> None:
        self.all_news: list[NewsArticle] = []
        self.daily_news: list[NewsArticle] = []  # 10 notizie del giorno
        self.current_day: int = -1
        self._load_news_pools()

    def _load_news_pools(self) -> None:
        """Carica tutte le notizie da data_news.py"""
        news_id: int = 0

        # Notizie generali
        for category, headlines in GENERAL_NEWS.items():
            for text in headlines:
                self.all_news.append(
                    NewsArticle(
                        id=f"gen_{news_id}",
                        text=text,
                        category=category,
                        news_type="general",
                    )
                )
                news_id += 1

        # Notizie sportive per squadra
        teams_data: dict[str, dict] = {
            "milan": SPORTS_NEWS_MILAN,
            "inter": SPORTS_NEWS_INTER,
            "juventus": SPORTS_NEWS_JUVENTUS,
            "udinese": SPORTS_NEWS_UDINESE,
        }

        for team, categories in teams_data.items():
            for category, headlines in categories.items():
                for text in headlines:
                    self.all_news.append(
                        NewsArticle(
                            id=f"sport_{team}_{news_id}",
                            text=text,
                            category=category,
                            news_type="sports",
                            team=team,
                        )
                    )
                    news_id += 1

        # Notizie sportive generali (neutre)
        for text in SPORTS_NEWS_GENERAL:
            self.all_news.append(
                NewsArticle(
                    id=f"sport_gen_{news_id}",
                    text=text,
                    category="neutral",
                    news_type="sports",
                    team="general",
                )
            )
            news_id += 1

    def generate_daily_news(self, day: int) -> None:
        """
        Genera 10 notizie per il giorno corrente:
        - 3 notizie 08:00-12:00
        - 3 notizie 12:01-16:00
        - 2 notizie 16:01-19:00
        - 2 notizie 19:01-07:59

        Mix equilibrato di generali/sportive e categorie
        """
        if day == self.current_day:
            return  # Già generate per oggi

        self.current_day = day

        # Reset flag shown_today per tutte le notizie
        for news in self.all_news:
            news.shown_today = False

        # Pool di notizie disponibili (non viste)
        available: list[NewsArticle] = [n for n in self.all_news if not n.seen]

        if len(available) < 10:
            # Se non ci sono abbastanza notizie non viste, ricicla alcune viste
            available = self.all_news.copy()

        # Selezione bilanciata
        selected: list[NewsArticle] = self._balanced_selection(available, 10)

        # Marca come shown_today
        for news in selected:
            news.shown_today = True

        self.daily_news = selected

    def _balanced_selection(self, pool: list[NewsArticle], count: int) -> list[NewsArticle]:
        """
        Seleziona 'count' notizie dal pool in modo bilanciato:
        - Mix generale/sportive
        - Non tutte positive o tutte negative
        - Nessuna notizia ripetuta
        """
        if len(pool) < count:
            return random.sample(pool, len(pool))

        # Separa generale e sportive
        general_pool: list[NewsArticle] = [n for n in pool if n.news_type == "general"]
        sports_pool: list[NewsArticle] = [n for n in pool if n.news_type == "sports"]

        # Almeno 3 sportive, 3 generali (se possibile)
        min_sports: int = min(3, len(sports_pool))
        min_general: int = min(3, len(general_pool))

        selected_sports: list[NewsArticle] = (
            random.sample(sports_pool, min_sports) if sports_pool else []
        )
        selected_general: list[NewsArticle] = (
            random.sample(general_pool, min_general) if general_pool else []
        )

        selected: list[NewsArticle] = selected_sports + selected_general

        # Riempi il resto casualmente
        remaining_pool: list[NewsArticle] = [n for n in pool if n not in selected]
        remaining_count: int = count - len(selected)

        if remaining_count > 0 and remaining_pool:
            selected += random.sample(remaining_pool, min(remaining_count, len(remaining_pool)))

        # Shuffle finale
        random.shuffle(selected)

        return selected[:count]

    def get_news_for_time_slot(self, game_minutes: float) -> list[NewsArticle]:
        """
        Restituisce le notizie per la fascia oraria corrente:
        - 08:00-12:00 (480-720): prime 3
        - 12:01-16:00 (721-960): 3 successive
        - 16:01-19:00 (961-1140): 2 successive
        - 19:01-07:59 (1141-479): ultime 2
        """
        if not self.daily_news:
            return []

        minutes_in_day: int = int(game_minutes % 1440)

        if 480 <= minutes_in_day <= 720:  # 08:00-12:00
            return self.daily_news[0:3]
        elif 721 <= minutes_in_day <= 960:  # 12:01-16:00
            return self.daily_news[3:6]
        elif 961 <= minutes_in_day <= 1140:  # 16:01-19:00
            return self.daily_news[6:8]
        else:  # 19:01-07:59
            return self.daily_news[8:10]

    def mark_news_as_seen(self, news_id: str) -> None:
        """Marca una notizia come vista (non ricomparirà mai più)"""
        for news in self.all_news:
            if news.id == news_id:
                news.seen = True
                return

    def get_mood_effect(self, news: NewsArticle) -> float:
        """Restituisce l'effetto mood della notizia"""
        return MOOD_EFFECTS.get(news.category, 0.0)

    def reset_daily_flags(self) -> None:
        """A fine giornata: resetta shown_today"""
        for news in self.all_news:
            news.shown_today = False

    def get_available_count(self) -> int:
        """Conta quante notizie non viste rimangono"""
        return len([n for n in self.all_news if not n.seen])
