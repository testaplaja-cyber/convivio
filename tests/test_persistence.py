import os
from models import utils


def test_save_and_load_state(tmp_path, monkeypatch):
    # Redirect save paths to temporary directory
    monkeypatch.setattr(utils, "SAVE_PATH", str(tmp_path / "save_state.json"))
    monkeypatch.setattr(utils, "SAVES_DIR", str(tmp_path / "saves"))

    payload = {"slot_info": "Test 00:00", "rare": {}}
    utils.save_state(payload)

    loaded = utils.load_save()
    assert isinstance(loaded, dict)
    assert loaded.get("slot_info") == "Test 00:00"


def test_save_to_and_load_from_slot(tmp_path, monkeypatch):
    monkeypatch.setattr(utils, "SAVES_DIR", str(tmp_path / "saves"))
    payload = {"slot_info": "SlotTest"}

    ok = utils.save_to_slot(payload, 0)
    assert ok is True

    loaded = utils.load_from_slot(0)
    assert loaded is not None
    assert loaded.get("slot_info") == "SlotTest"

    # Invalid slot
    assert utils.save_to_slot(payload, -1) is False
    assert utils.load_from_slot(999) is None
