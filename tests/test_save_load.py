import os
import json
from models import save_state, load_save


def test_save_and_load_roundtrip(tmp_path):
    save_path = tmp_path / "save_state.json"
    payload = {"rare": {"a": 1}, "window": {}, "weather": {}, "fridge": {}, "pantry": {}}

    # write using save_state by monkeypatching SAVE_PATH
    import models

    orig = getattr(models, 'SAVE_PATH', None)
    models.SAVE_PATH = str(save_path)

    try:
        save_state(payload)
        loaded = load_save()
        assert isinstance(loaded, dict)
        assert loaded.get("rare", {}).get("a") == 1
    finally:
        if orig is None:
            delattr(models, 'SAVE_PATH')
        else:
            models.SAVE_PATH = orig
