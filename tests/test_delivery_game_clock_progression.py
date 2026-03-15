from main import Game


def test_delivery_arrives_after_wait_action_advances_game_clock() -> None:
    game = Game()

    assert game.delivery_system.start_delivery("Pizza") is True
    assert game.delivery.active is True
    assert game.delivery.arrived is False

    # Advance in-game time via action resolver (simulates sofa/wait jump)
    eta_game_min = max(1.0, game.delivery.eta_game_min)
    game._resolve_action("WAIT", int(eta_game_min + 1))

    # One frame is enough for systems to process new state
    intents = game.run_with_intents(frames=1)

    assert game.delivery.arrived is True
    assert any(i.intent_type.name == "DELIVERY_ARRIVED" for i in intents)
