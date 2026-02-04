from types import SimpleNamespace

from ui.dialogue_ui import queue_popup, pump_popups


def test_queue_and_pump_popup_calls_show():
    g = SimpleNamespace()
    # dialogue.show should capture the arguments
    recorded = {}

    def show(title, lines, choices):
        recorded['args'] = (title, lines, choices)

    g.dialogue = SimpleNamespace(open=False, show=show, close=lambda: None)
    g.popup_queue = []

    queue_popup(g, "Titolo", ["linea1"], None)
    assert len(g.popup_queue) == 1

    pump_popups(g)
    assert 'args' in recorded
    assert recorded['args'][0] == "Titolo"
