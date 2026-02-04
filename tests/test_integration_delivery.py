import random

from main import Game
from models.intents import IntentType


def test_delivery_integration_flow():
    game = Game()

    npc_states = getattr(game, 'npc_system', None).npc_states
    assert npc_states
    owner = npc_states[0].character.name

    game.person_wallets = getattr(game, 'person_wallets', {})
    game.person_wallets[owner] = 100000.0

    spesa_items = [('Latte', 1)]
    ok = game.delivery_system.start_spesa_delivery(owner=owner, spesa_items=spesa_items)
    assert ok

    pending = [d for d in getattr(game, 'pending_deliveries', []) if d.owner == owner]
    assert pending
    d = pending[0]

    game.real_elapsed = d.ordered_at_real + d.eta_real
    intents = game.run_with_intents(frames=2)

    assert any(i.intent_type == IntentType.DELIVERY_ARRIVED for i in intents)
