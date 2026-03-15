"""Handler per la gestione delle notizie nel gioco"""

from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from game_protocol import GameProtocol as GameType
    from systems.news import NewsArticle


class NewsHandler:
    """Gestisce tutte le operazioni relative alle notizie"""

    def __init__(self, game: "GameType") -> None:
        self.game = game

    def generate_daily_news(self, day: int) -> None:
        """Generate daily news for a specific day."""
        if self.game.news_system:
            self.game.news_system.generate_daily_news(day)

    def generate_news(self) -> tuple[str, float]:
        """Genera una notizia random basata sulla fascia oraria e umore PG"""
        if self.game.news_system:
            result: tuple[str, float] = self.game.news_system.get_daily_news(
                self.game.time, self.game.federica
            )
            return result
        # Fallback per compatibilità
        return "Nessuna notizia disponibile", 0.0

    def generate_sports_news(self) -> tuple[str, float]:
        """Genera una notizia sportiva random (stessa logica di generate_news)"""
        return self.generate_news()

    def open_phone_news(self) -> None:
        """Apre il menu notizie dal telefono"""
        self.show_news_menu()

    def show_news_menu(self) -> None:
        """Mostra menu con categorie di notizie"""
        from main import Choice

        lines = ["📺 Notizie\n", "Cosa vuoi vedere?"]

        choices = [
            Choice("SempreCalcio ⚽", "NEWS_SPORTS"),
            Choice("Pokt Nuz 📰", "NEWS_GENERAL"),
            Choice("Chiudi", "CLOSE"),
        ]

        self.game.say("Notizie", lines, choices)

    def show_news_viewer(self, news_type: str = "general") -> None:
        """Mostra visualizzatore notizie con scroll e gestione umore"""
        import random

        from main import Choice

        if self.game.news_system is None:
            self.game.say(
                "Notizie",
                ["Sistema notizie non disponibile."],
                [Choice("Chiudi", "CLOSE")],
            )
            return

        # Se il PG non è tifoso e prova a vedere notizie sportive
        if news_type == "sports" and self.game.fede.favorite_team == "none":
            messages = [
                "11 coglioni che corrono dietro a una palla.",
                "Meglio di guardare il calcio mi guardo la Formula 1.",
                "Non capisco cosa ci trovate nel calcio.",
                "Preferisco fare altro che guardare il calcio.",
            ]
            self.game.fede.add_frustrazione(0.03)  # Irritazione
            self.game.say(
                "SempreCalcio",
                [self.game.fede.voice(random.choice(messages))],
                [Choice("Indietro", "NEWS_MENU")],
            )
            return

        # Genera notizie per oggi se non ancora fatto
        self.game.news_system.generate_daily_news(self.game.time.day)

        # Ottieni notizie per la fascia oraria corrente
        current_news = cast(
            list["NewsArticle"],
            self.game.news_system.get_news_for_time_slot(self.game.time.minutes),
        )

        # Filtra per tipo
        if news_type == "sports":
            current_news = [n for n in current_news if n.news_type == "sports"]
        else:
            current_news = [n for n in current_news if n.news_type == "general"]

        if not current_news:
            # Fallback: se in questa fascia oraria manca la categoria richiesta,
            # mostra comunque una notizia dello stesso giorno per evitare un vicolo cieco.
            current_news = [
                n
                for n in self.game.news_system.daily_news
                if n.news_type == ("sports" if news_type == "sports" else "general")
            ]

        if not current_news:
            # Ultimo fallback: cerca nel catalogo globale una notizia del tipo richiesto.
            current_news = [
                n
                for n in self.game.news_system.all_news
                if n.news_type == ("sports" if news_type == "sports" else "general")
            ]

        if not current_news:
            self.game.say(
                "Notizie",
                [
                    self.game.fede.voice(
                        "Non ci sono notizie disponibili adesso in questa categoria."
                    ),
                    "Controlla più tardi.",
                ],
                [Choice("Indietro", "NEWS_MENU")],
            )
            return

        # Mostra la prima notizia non ancora vista
        unread_news: list[NewsArticle] = [n for n in current_news if not n.seen]

        if not unread_news:
            # Tutte viste, mostra comunque la prima
            news_to_show = current_news[0]
        else:
            news_to_show = unread_news[0]
        # mypy: news_to_show is NewsArticle

        # Marca come vista
        self.game.news_system.mark_news_as_seen(news_to_show.id)

        # Applica effetto mood base
        mood_effect = self.game.news_system.get_mood_effect(news_to_show)

        # MOOD EXTRA per squadra del cuore
        extra_mood = 0.0
        if (
            news_type == "sports"
            and self.game.fede.favorite_team
            and self.game.fede.favorite_team != "none"
        ):
            # Se la notizia è della mia squadra
            if news_to_show.team == self.game.fede.favorite_team:
                # Amplifica l'effetto mood (x2)
                if news_to_show.category == "very_positive":
                    extra_mood = -0.04  # Doppio effetto positivo
                elif news_to_show.category == "positive":
                    extra_mood = -0.02
                elif news_to_show.category == "negative":
                    extra_mood = 0.02
                elif news_to_show.category == "very_negative":
                    extra_mood = 0.04  # Doppio effetto negativo

        total_mood = mood_effect + extra_mood
        self.game.fede.add_frustrazione(total_mood)

        # Determina icona
        if news_to_show.news_type == "sports":
            icon = "⚽"
        else:
            icon = "📰"

        # Colore basato su categoria
        category_labels = {
            "very_positive": "OTTIMA NOTIZIA",
            "positive": "Buona notizia",
            "neutral": "Notizia",
            "negative": "Cattiva notizia",
            "very_negative": "PESSIMA NOTIZIA",
        }

        label = category_labels.get(news_to_show.category, "Notizia")

        lines = [
            f"{icon} {label}\n",
            news_to_show.text,
        ]

        # Aggiungi info su mood effect se significativo
        if abs(total_mood) > 0.01:
            if total_mood < 0:
                lines.append(f"\n(Ti senti {'molto ' if abs(total_mood) > 0.03 else ''}meglio)")
            else:
                lines.append(f"\n(Ti senti {'molto ' if abs(total_mood) > 0.03 else ''}peggio)")

        # Scelta: avanti o chiudi
        choices = []
        if len(unread_news) > 1:
            if news_type == "sports":
                choices.append(Choice("Prossima notizia", "NEWS_SPORTS"))
            else:
                choices.append(Choice("Prossima notizia", "NEWS_GENERAL"))
        choices.append(Choice("Indietro", "NEWS_MENU"))
        choices.append(Choice("Chiudi", "CLOSE"))

        title = "SempreCalcio" if news_type == "sports" else "Pokt Nuz"
        self.game.say(title, lines, choices)
