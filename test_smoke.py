import random
from typing import TYPE_CHECKING, Any, cast

import pygame

from handlers.lottery_handler import LotteryHandler

if TYPE_CHECKING:
    pass
from models.character import Federica
from models.game_state import LotteryState
from models.meta import PROTAGONIST_LEVEL_3, generate_random_roommates
from systems.npc import NPCSystem


class FakeBank:
    def __init__(self, saldo=100.0):
        self.saldo = saldo

    def spend(self, amount, reason):
        if self.saldo >= amount:
            self.saldo -= amount
            return True
        return False

    def earn(self, amount, reason):
        self.saldo += amount


class FakeTime:
    def __init__(self):
        self.day = 0
        self.minutes = 0.0


class FakeGame:
    def __getattr__(self, name: str) -> Any:
        return None


if __name__ == "__main__":
    random.seed(1)
    G = cast(Any, FakeGame())
    G.time = FakeTime()
    G.bank = FakeBank(500.0)
    G.person_wallets = {}
    G.lottery = LotteryState()
    G.room = type(
        "R", (), {"left": 0, "right": 800, "top": 0, "bottom": 600, "centerx": 400, "centery": 300}
    )()
    G.objects = []
    # create a Federica with a valid body rect to avoid collision errors
    G.fede = Federica(name=PROTAGONIST_LEVEL_3.name)
    G.fede.body = pygame.Rect(350, 250, 64, 128)
    G.roommates = generate_random_roommates(3)
    for rm in G.roommates:
        G.person_wallets[rm.name] = 30.0
    G.fridge = type("F", (), {"items": [type("I", (), {"nutrition": 0.6})()]})()
    G.social_system = type("S", (), {"state": type("st", (), {"relationships": {}})()})()

    npc_sys = NPCSystem(G)
    try:
        npc_sys.initialize_npcs()
    except Exception as e:
        print("initialize_npcs error:", e)
    lot = LotteryHandler(G)
    G.lottery_handler = lot

    print("NPC count:", len(npc_sys.npc_states))
    if npc_sys.npc_states:
        owner = npc_sys.npc_states[0].character.name
        print("Owner", owner, "wallet before", G.person_wallets.get(owner))
        lot.buy_quick_ticket(owner, 1)
        print("Tickets (npc):", G.lottery.npc_tickets)
        print("Wallet after purchase", G.person_wallets.get(owner))

    from config import LOTTERY_DRAW_DAYS, LOTTERY_DRAW_HOUR

    G.time.day = LOTTERY_DRAW_DAYS[0]
    G.time.minutes = LOTTERY_DRAW_HOUR * 60
    lot.update_lottery()

    print("Lottery total won (global):", G.lottery.total_won)
    for rm in G.roommates:
        print(rm.name, "wallet:", G.person_wallets.get(rm.name))
    print("Fake bank saldo (player):", G.bank.saldo)
    print("SMOKE TEST DONE")
