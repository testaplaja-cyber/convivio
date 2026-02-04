"""Helper to load protagonist/NPC traits and MILANO profiles from data files.

Provides a single `load_traits_for` function with safe fallbacks so multiple
Character classes can reuse the same loading logic.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from models.archetypes import compute_archetype

logger = logging.getLogger(__name__)


def _data_path() -> Path:
    return Path(__file__).resolve().parent.parent / "data" / "protagonists_traits.json"


def load_traits_for(name: str) -> tuple[list[str], dict[str, int], str]:
    """Load `traits` and `milano` for `name` from the canonical JSON.

    Returns (traits, milano_dict, archetype). If file/entry missing returns
    ([], default_milano, "Nessuno").
    """
    default_milano = {"M": 1, "I": 1, "L": 1, "A": 1, "N": 1, "O": 1}
    traits: list[str] = []
    milano = default_milano.copy()
    archetype = "Nessuno"

    try:
        p = _data_path()
        if not p.exists():
            return traits, milano, archetype

        with p.open("r", encoding="utf-8") as fh:
            prot = json.load(fh)

        # prot expected as list of dicts with keys: name, traits, milano
        for entry in prot:
            if not isinstance(entry, dict):
                continue
            if entry.get("name") == name:
                traits = list(entry.get("traits", []))
                mm = entry.get("milano") or {}
                if isinstance(mm, dict):
                    for k, v in mm.items():
                        try:
                            milano[str(k)] = int(v)
                        except Exception as e:
                            logger.debug(
                                "Failed parsing milano value %s=%s: %s", k, v, e, exc_info=True
                            )
                # compute archetype if possible
                try:
                    archetype = compute_archetype(traits, milano)
                except Exception as e:
                    logger.debug("compute_archetype failed in traits_loader: %s", e, exc_info=True)
                    archetype = "Nessuno"
                break
    except Exception as e:
        # Any IO/parse error -> return defaults
        logger.debug("load_traits_for failed: %s", e, exc_info=True)
        return traits, milano, archetype

    return traits, milano, archetype
