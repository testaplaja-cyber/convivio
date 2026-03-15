"""Type definitions for main game module."""

from typing import TYPE_CHECKING, Literal, TypedDict

if TYPE_CHECKING:
    import pygame

from models.character import Item


class ActiveNPCDialogue(TypedDict, total=False):
    npc_name: str
    dialogue_text: str
    affinity_delta: float
    frustration_delta: float


class NearbyObjectCandidate(TypedDict):
    type: Literal["object"]
    id: str
    rect: "pygame.Rect"


class NearbyItemCandidate(TypedDict):
    type: Literal["item"]
    item: Item
    rect: "pygame.Rect"


class NearbyNPCCandidate(TypedDict):
    type: Literal["npc"]
    id: str
    rect: None


NearbyCandidate = NearbyObjectCandidate | NearbyItemCandidate | NearbyNPCCandidate


class HoveredWorldItem(TypedDict):
    id: Literal["world_item"]
    item: Item
    rect: "pygame.Rect"


HoveredResult = NearbyObjectCandidate | HoveredWorldItem


class ItemPayload(TypedDict):
    name: str
    nutrition: float
    created_game_min: float
    base_quality: float
    source: str
    stored_in_fridge: bool
    correct_storage: bool
    correct_ingredients: bool


class WindowPayload(TypedDict):
    dirt: float
    last_clean_day: int
    wind_chain_active: bool
    wind_chain_step: int
    wind_chain_start_game_min: float


class WeatherPayload(TypedDict):
    kind: str
    next_change_game_min: float


class LotteryPayload(TypedDict, total=False):
    total_spent: float
    total_won: float
    last_draw_day: int
    last_draw_game_minutes: float
    winning_history: list[tuple[int, int, float] | tuple[int, int, float, list[int]]]
    number_frequency: dict[str, int]
    npc_tickets: list[dict[str, list[int]]]
    tickets_by_person: dict[str, int]
    scratch_played_by_person: dict[str, int]
    dieci_played_by_person: dict[str, int]
    last_processed_draw_day: int


class BankPayload(TypedDict):
    saldo: float
    ultimo_movimento: str
    history: list[tuple[str, float, str]]


class NewsPayload(TypedDict):
    last_sports_check_day: int
    milan_last_result: str
    articles: list[tuple[str, str, float]]


class SavePayload(TypedDict, total=False):
    slot_info: str
    rare: dict
    learned_recipes: list[str]
    tv_cooking_show_today_shown: bool
    window: WindowPayload
    weather: WeatherPayload
    fridge: dict[str, list[ItemPayload]]
    pantry: dict[str, list[ItemPayload]]
    lottery: LotteryPayload
    bank: BankPayload
    news: NewsPayload


def parse_int_payload(value: object | None) -> int | None:
    """Best-effort conversion for action payloads carrying numeric values."""
    if value is None:
        return None
    try:
        return int(str(value))
    except (TypeError, ValueError):
        return None
