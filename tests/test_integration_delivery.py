from main import Game
from models.food import FoodItem
from models.intents import IntentType


def test_delivery_integration_flow():
    game = Game()

    npc_states = getattr(game, "npc_system", None).npc_states
    assert npc_states
    owner = npc_states[0].character.name

    game.person_wallets = getattr(game, "person_wallets", {})
    game.person_wallets[owner] = 100000.0

    spesa_items = [("Latte", 1)]
    ok = game.delivery_system.start_spesa_delivery(owner=owner, spesa_items=spesa_items)
    assert ok

    pending = [d for d in getattr(game, "pending_deliveries", []) if d.owner == owner]
    assert pending
    d = pending[0]

    game.time.minutes += d.eta_game_min
    game.real_elapsed = d.ordered_at_real + d.eta_real
    intents = game.run_with_intents(frames=2)

    assert any(i.intent_type == IntentType.DELIVERY_ARRIVED for i in intents)


def test_player_delivery_arrival_shows_pickup_popup():
    game = Game()

    ok = game.delivery_system.start_delivery("Pizza")
    assert ok

    game.time.minutes += game.delivery.eta_game_min
    game.real_elapsed = game.delivery.ordered_at_real + game.delivery.eta_real
    intents = game.run_with_intents(frames=1)

    assert any(i.intent_type == IntentType.DELIVERY_ARRIVED for i in intents)
    assert game.delivery.arrived is True

    popup = next((p for p in game.popup_queue if p[0] == "Citofono"), None)
    assert popup is not None, "Expected Citofono popup when player delivery arrives"

    _title, _lines, choices = popup
    assert any(
        c.action == "DELIVERY_PICKUP" for c in choices
    ), "Expected DELIVERY_PICKUP action in arrival popup choices"


def test_player_spesa_pickup_from_door_without_cooking_system():
    game = Game()

    # Simula un ordine spesa arrivato alla porta.
    game.delivery.reset()
    game.delivery.active = True
    game.delivery.arrived = True
    game.delivery.lost = False
    game.delivery.picked_up = False
    game.delivery.is_spesa = True
    game.delivery.spesa_items = [("Latte", 1)]
    game.delivery.spesa_current_index = 0

    # Regressione: anche senza cooking_system il ritiro deve funzionare.
    game.cooking_system = None

    game.interact("porta")

    assert game.dialogue.open is True
    assert game.dialogue.title == "Organizza spesa"
    actions = [c.action for c in game.dialogue.choices]
    assert "SPESA_STORE_ITEM" in actions


def test_delivery_store_fridge_respects_player_choice():
    game = Game()

    # Simula un delivery arrivato da ritirare.
    game.delivery.reset()
    game.delivery.active = True
    game.delivery.arrived = True
    game.delivery.lost = False
    game.delivery.picked_up = False

    # Caso regressione: item da dispensa ma scelta esplicita "Metti in frigo".
    item = FoodItem(
        name="Pane",
        nutrition=0.5,
        created_game_min=game.time.minutes,
        base_quality=2,
        source="delivery",
        stored_in_fridge=False,
        correct_storage="pantry",
    )

    game._resolve_action("DELIVERY_STORE_FRIDGE", item)

    assert game.delivery.picked_up is True
    assert game.delivery.active is False
    assert any(it.name == "Pane" for it in game.fridge.items)
    assert not any(it.name == "Pane" for it in game.pantry.items)


def test_spesa_store_item_in_fridge_adds_to_fridge():
    game = Game()

    game.delivery.reset()
    game.delivery.active = True
    game.delivery.arrived = True
    game.delivery.lost = False
    game.delivery.is_spesa = True
    game.delivery.spesa_items = [("Pollo", 1)]
    game.delivery.spesa_current_index = 0

    # Evita dipendenze da cooking system nel test di azione pura.
    game.cooking_system = None

    game._resolve_action("SPESA_STORE_ITEM", ("Pollo", 1, "fridge"))

    assert any(it.name == "Pollo" for it in game.fridge.items)
    assert not any(it.name == "Pollo" for it in game.pantry.items)


def test_fridge_dialog_shows_available_ingredients():
    game = Game()

    # Rende il test deterministico: nessun seed automatico.
    game.fridge.seed_if_empty = lambda _minutes: None
    game.fridge.items = []
    game.fridge.items.append(
        FoodItem(
            name="Pollo",
            nutrition=0.5,
            created_game_min=game.time.minutes,
            base_quality=2,
            source="delivery",
            stored_in_fridge=True,
            correct_storage="fridge",
            is_raw=True,
        )
    )

    game.interact("frigo")

    assert game.dialogue.open is True
    assert game.dialogue.title == "Frigo"
    assert any("Pollo" in line for line in game.dialogue.lines)
