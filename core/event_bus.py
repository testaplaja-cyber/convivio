"""Sistema di eventi centralizzato per disaccoppiare componenti del gioco."""

from collections import defaultdict
from collections.abc import Callable
import logging
from typing import Any

logger = logging.getLogger(__name__)


class EventBus:
    """
    Event bus per comunicazione disaccoppiata tra componenti.

    Permette ai componenti di comunicare senza riferimenti diretti,
    facilitando testing, modularità e estensibilità.

    Example:
        >>> bus = EventBus()
        >>> bus.subscribe("player_moved", lambda x, y: print(f"Moved to {x},{y}"))
        >>> bus.emit("player_moved", x=10, y=20)
        Moved to 10,20
    """

    def __init__(self) -> None:
        """Inizializza event bus con registri vuoti."""
        self._listeners: dict[str, list[Callable]] = defaultdict(list)
        self._event_history: list[tuple[str, dict[str, Any]]] = []
        self._max_history: int = 100

    def subscribe(self, event_name: str, callback: Callable) -> None:
        """
        Registra un callback per un evento specifico.

        Args:
            event_name: Nome evento da ascoltare (es. "player_died")
            callback: Funzione da chiamare quando evento si verifica

        Example:
            >>> def on_cook(food): print(f"Cooked {food}")
            >>> bus.subscribe("food_cooked", on_cook)
        """
        self._listeners[event_name].append(callback)

    def unsubscribe(self, event_name: str, callback: Callable) -> None:
        """
        Rimuove un callback da un evento.

        Args:
            event_name: Nome evento
            callback: Callback da rimuovere
        """
        if event_name in self._listeners:
            self._listeners[event_name].remove(callback)

    def emit(self, event_name: str, **kwargs: Any) -> None:
        """
        Emette un evento, chiamando tutti i callback registrati.

        Args:
            event_name: Nome evento da emettere
            **kwargs: Parametri da passare ai callback

        Example:
            >>> bus.emit("frustration_changed", amount=0.5, reason="cold_food")
        """
        # Salva in history
        if len(self._event_history) >= self._max_history:
            self._event_history.pop(0)
        self._event_history.append((event_name, kwargs))

        # Chiama tutti i listener
        for callback in self._listeners.get(event_name, []):
            try:
                callback(**kwargs)
            except Exception as e:
                logger.exception(
                    "Error in event handler for '%s': %s", event_name, e, exc_info=True
                )

    def clear(self, event_name: str | None = None) -> None:
        """
        Rimuove tutti i listener per un evento (o tutti gli eventi).

        Args:
            event_name: Nome evento da pulire (None = tutti)
        """
        if event_name:
            self._listeners.pop(event_name, None)
        else:
            self._listeners.clear()

    def get_history(self, event_name: str | None = None, limit: int = 10) -> list[tuple[str, dict]]:
        """
        Ritorna storia eventi recenti (utile per debug).

        Args:
            event_name: Filtra per evento specifico (None = tutti)
            limit: Numero massimo eventi da ritornare

        Returns:
            Lista di (event_name, kwargs) tuple
        """
        history = self._event_history
        if event_name:
            history = [(name, data) for name, data in history if name == event_name]
        return history[-limit:]
