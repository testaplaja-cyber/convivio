"""Simple ResourceManager for images with caching and fallback.

Provides `load_image(path, scale)` which returns a pygame.Surface. If the
file doesn't exist or loading fails, returns a placeholder surface and logs
warnings.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

if TYPE_CHECKING:
    import pygame

# `pg` may be the pygame module or None at runtime; annotate to satisfy mypy
pg: Any

try:
    import pygame as _pg

    pg = _pg
except Exception as e:  # pragma: no cover - pygame optional in static analysis
    logger = logging.getLogger(__name__)
    logger.debug("pygame import failed in ResourceManager: %s", e, exc_info=True)
    pg = None

logger = logging.getLogger(__name__)


class ResourceManager:
    def __init__(self, assets_root: str | Path | None = None) -> None:
        self.assets_root = Path(assets_root) if assets_root else Path(".")
        self._images: dict[str, pygame.Surface | None] = {}

    def _placeholder(
        self, w: int = 64, h: int = 64, color: tuple[int, int, int] = (200, 0, 0)
    ) -> pygame.Surface | None:
        """Create a simple placeholder surface when loading fails."""
        if pg is None:
            return None
        surf = pg.Surface((w, h))
        surf.fill(color)
        # explicitly cast to the pygame Surface for static checkers
        return cast("pygame.Surface", surf)

    def load_image(self, rel_path: str, scale: float | None = None) -> pygame.Surface | None:
        """Load and cache an image.

        Args:
            rel_path: path relative to assets_root
            scale: optional uniform scale (e.g. 0.12)
        Returns:
            pygame.Surface or placeholder on failure
        """
        key = f"{rel_path}@{scale}"
        if key in self._images:
            return self._images[key]

        full_path = (self.assets_root / rel_path).resolve()
        if pg is None:
            logger.warning("pygame not available; can't load image %s", full_path)
            return None

        if not full_path.exists():
            logger.warning("Asset not found: %s", full_path)
            img = self._placeholder()
            self._images[key] = img
            return img

        try:
            loaded = cast("pygame.Surface", pg.image.load(str(full_path)).convert_alpha())
            if scale:
                w, h = loaded.get_size()
                loaded = pg.transform.scale(loaded, (int(w * scale), int(h * scale)))
            img = loaded
        except Exception as e:
            logger.warning("Failed to load image %s: %s", full_path, e, exc_info=True)
            img = self._placeholder()

        self._images[key] = img
        return img
