import os
from core.resource_manager import ResourceManager


def test_load_missing_image_returns_placeholder(tmp_path, monkeypatch):
    # Ensure pygame is importable but creates Surfaces; if not, skip
    try:
        import pygame
    except Exception:
        pytest.skip("pygame not available")

    assets = tmp_path / "assets"
    assets.mkdir()
    rm = ResourceManager(assets_root=assets)

    img = rm.load_image("nonexistent.png")
    assert img is not None
    # placeholder expected to have size 64x64 by default
    assert img.get_width() == 64 and img.get_height() == 64


def test_caching_of_loaded_placeholder(tmp_path):
    try:
        import pygame
    except Exception:
        pytest.skip("pygame not available")

    assets = tmp_path / "assets"
    assets.mkdir()
    rm = ResourceManager(assets_root=assets)

    img1 = rm.load_image("missing.png")
    img2 = rm.load_image("missing.png")
    assert img1 is img2
