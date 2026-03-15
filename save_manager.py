"""Robust save/load system for CONVIVIO game.

Features:
- Versioning support for save file migration
- Checksum validation for corruption detection
- Automatic backups before each save
- Graceful error recovery
- JSON pretty-printing for readability

Supports:
- Saving game state to JSON
- Loading game state from JSON with version compatibility
- Backing up old saves
- Recovering from corrupted saves

Usage:
    from save_manager import SaveManager

    save_mgr = SaveManager("saves/", "save_state.json")

    # Save game
    save_mgr.save_game(game)

    # Load game
    game = save_mgr.load_game()
"""

from datetime import datetime
import hashlib
import json
from pathlib import Path
import shutil
import sys
from typing import Any, TypeVar

sys.path.insert(0, str(Path(__file__).parent))

import logging

from logger import log_error, log_info, log_load, log_save, log_warning

logger = logging.getLogger(__name__)

T = TypeVar("T")


# ============================================================================
# Configuration
# ============================================================================

SAVE_VERSION = "1.0"  # Update when save format changes
MAX_BACKUPS = 10  # Keep last N backup saves
BACKUP_SUFFIX = ".backup"
CHECKPOINT_SUFFIX = ".checkpoint"


# ============================================================================
# Save Manager
# ============================================================================


class SaveManager:
    """Manages saving and loading game state with robustness features.

    Attributes:
        save_dir: Directory to store saves
        save_filename: Filename for save file
        checksum_key: Key for storing checksum in JSON
    """

    def __init__(
        self,
        save_dir: str | Path = "saves/",
        save_filename: str = "save_state.json",
    ) -> None:
        """Initialize save manager.

        Args:
            save_dir: Directory to store save files
            save_filename: Name of main save file
        """
        self.save_dir = Path(save_dir)
        self.save_filename = save_filename
        self.save_path = self.save_dir / self.save_filename
        self.checksum_key = "_checksum"

        # Create save directory if needed
        self.save_dir.mkdir(parents=True, exist_ok=True)
        log_info("SaveManager", f"Initialized: {self.save_dir}")

    # ========================================================================
    # Saving
    # ========================================================================

    def _create_backup(self) -> None:
        """Create backup of current save file before overwriting."""
        if not self.save_path.exists():
            return

        # Generate backup name with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_stem = Path(self.save_filename).stem
        backup_name = f"{backup_stem}_{timestamp}{BACKUP_SUFFIX}.json"
        backup_path = self.save_dir / backup_name

        try:
            shutil.copy2(self.save_path, backup_path)
            log_info("SaveManager", f"Backup created: {backup_name}")

            # Cleanup old backups if too many
            self._cleanup_old_backups()
        except Exception as e:
            logger.exception("Failed to backup save: %s", e, exc_info=True)
            log_warning("SaveManager", f"Failed to backup: {e}")

    def _cleanup_old_backups(self) -> None:
        """Remove old backup files, keeping only latest MAX_BACKUPS."""
        backups = sorted(
            self.save_dir.glob(f"*{BACKUP_SUFFIX}.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )

        for backup in backups[MAX_BACKUPS:]:
            try:
                backup.unlink()
                log_info("SaveManager", f"Cleaned up old backup: {backup.name}")
            except Exception as e:
                logger.exception("Failed to cleanup backup: %s", e, exc_info=True)
                log_warning("SaveManager", f"Failed to cleanup backup: {e}")

    def _compute_checksum(self, data: dict[str, Any]) -> str:
        """Compute checksum of data (excluding checksum field itself).

        Args:
            data: Data dictionary to checksum

        Returns:
            Hex string of SHA256 checksum
        """
        # Remove existing checksum to avoid circular dependency
        data_copy = {k: v for k, v in data.items() if k != self.checksum_key}

        # Serialize consistently
        json_str = json.dumps(data_copy, sort_keys=True, separators=(",", ":"))

        # Compute SHA256
        return hashlib.sha256(json_str.encode()).hexdigest()

    def save_game(self, game: Any) -> bool:
        """Save game state to JSON file.

        Args:
            game: Game instance to save

        Returns:
            True if save successful, False otherwise
        """
        try:
            # Create backup of existing save
            self._create_backup()

            # Prepare save data
            save_data = self._serialize_game(game)

            # Add metadata
            save_data["_meta"] = {
                "version": SAVE_VERSION,
                "timestamp": datetime.now().isoformat(),
            }

            # Compute and add checksum
            save_data[self.checksum_key] = self._compute_checksum(save_data)

            # Write to file
            with open(self.save_path, "w", encoding="utf-8") as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)

            file_size = self.save_path.stat().st_size
            log_save(str(self.save_path), True, file_size)
            return True

        except Exception as e:
            logger.exception("Save failed: %s", e, exc_info=True)
            log_error("SaveManager", f"Save failed: {e}")
            log_save(str(self.save_path), False)
            return False

    def _serialize_game(self, game: Any) -> dict[str, Any]:
        """Convert game state to serializable dictionary.

        Args:
            game: Game instance

        Returns:
            Dictionary representing game state
        """

        def serialize_food_item(item: Any) -> dict[str, Any]:
            return {
                "name": getattr(item, "name", ""),
                "nutrition": float(getattr(item, "nutrition", 0.0) or 0.0),
                "created_game_min": float(getattr(item, "created_game_min", 0.0) or 0.0),
                "base_quality": int(getattr(item, "base_quality", 1) or 1),
                "source": getattr(item, "source", "unknown"),
                "stored_in_fridge": bool(getattr(item, "stored_in_fridge", False)),
                "correct_storage": getattr(item, "correct_storage", "fridge"),
                "correct_ingredients": bool(getattr(item, "correct_ingredients", True)),
                "is_raw": bool(getattr(item, "is_raw", False)),
                "is_hot": bool(getattr(item, "is_hot", False)),
                "owner": getattr(item, "owner", None),
            }

        def serialize_inventory(container: Any) -> list[dict[str, Any]]:
            items = getattr(container, "items", []) if container else []
            return [serialize_food_item(item) for item in items]

        bank = getattr(game, "bank", None)
        lottery = getattr(game, "lottery", None)
        delivery = getattr(game, "delivery", None)
        time_state = getattr(game, "time", None)
        fede = getattr(game, "fede", None)
        fede_needs = getattr(fede, "needs", None) if fede else None

        return {
            "time": {
                "minutes": float(getattr(time_state, "minutes", 0.0) or 0.0),
                "day": int(getattr(time_state, "day", 0) or 0),
            },
            "fede": {
                "name": getattr(fede, "name", ""),
                "needs": {
                    "meals_today": int(getattr(fede_needs, "meals_today", 0) or 0),
                    "sleep_today_hours": float(
                        getattr(fede_needs, "sleep_today_hours", 0.0) or 0.0
                    ),
                    "frustrazione": float(getattr(fede_needs, "frustrazione", 0.0) or 0.0),
                    "hygiene_today": float(getattr(fede_needs, "hygiene_today", 0.0) or 0.0),
                    "bathroom_today": float(getattr(fede_needs, "bathroom_today", 0.0) or 0.0),
                },
            },
            "bank": {
                "saldo": float(getattr(bank, "saldo", 0.0) or 0.0),
            },
            "lottery": {
                "tickets": int(getattr(lottery, "tickets", 0) or 0),
            },
            "inventory": {
                "fridge": serialize_inventory(getattr(game, "fridge", None)),
                "pantry": serialize_inventory(getattr(game, "pantry", None)),
            },
            "delivery": {
                "active": bool(getattr(delivery, "active", False)),
                "arrived": bool(getattr(delivery, "arrived", False)),
                "picked_up": bool(getattr(delivery, "picked_up", False)),
                "lost": bool(getattr(delivery, "lost", False)),
                "food": getattr(delivery, "food", None),
                "nutrition": float(getattr(delivery, "nutrition", 0.0) or 0.0),
                "quality": int(getattr(delivery, "quality", 1) or 1),
                "eta_real": float(getattr(delivery, "eta_real", 0.0) or 0.0),
            },
            "roommates": [
                getattr(roommate, "name", "") for roommate in getattr(game, "roommates", [])
            ],
            "person_wallets": getattr(game, "person_wallets", {}),
            "person_spesa": getattr(game, "person_spesa", {}),
        }

    # ========================================================================
    # Loading
    # ========================================================================

    def load_game(self) -> dict[str, Any] | None:
        """Load game state from JSON file.

        Returns:
            Dictionary with game state if successful, None if failed
        """
        if not self.save_path.exists():
            log_warning("SaveManager", f"Save file not found: {self.save_path}")
            return None

        try:
            with open(self.save_path, encoding="utf-8") as f:
                save_data = json.load(f)

            # Validate checksum
            if not self._validate_checksum(save_data):
                log_error("SaveManager", "Save file corrupted (checksum mismatch)")
                return self._recover_from_corruption()

            # Check version compatibility
            meta = save_data.get("_meta", {})
            version = meta.get("version", "unknown")

            if version != SAVE_VERSION:
                log_warning(
                    "SaveManager",
                    f"Save version mismatch: {version} != {SAVE_VERSION}",
                )
                save_data = self._migrate_save(save_data, version)

            log_load(str(self.save_path), True, version)
            result_data: dict[str, Any] = save_data
            return result_data

        except json.JSONDecodeError as e:
            logger.exception("Save file JSON decode error: %s", e, exc_info=True)
            log_error("SaveManager", f"Save file corrupted (JSON error): {e}")
            recovered: dict[str, Any] | None = self._recover_from_corruption()
            return recovered
        except Exception as e:
            logger.exception("Load failed: %s", e, exc_info=True)
            log_error("SaveManager", f"Load failed: {e}")
            return None

    def _validate_checksum(self, data: dict[str, Any]) -> bool:
        """Verify checksum of loaded data.

        Args:
            data: Loaded save data

        Returns:
            True if checksum valid, False otherwise
        """
        stored_checksum = data.get(self.checksum_key)
        if not stored_checksum:
            log_warning("SaveManager", "No checksum in save file")
            return False

        computed_checksum = self._compute_checksum(data)
        result: bool = stored_checksum == computed_checksum
        return result

    def _recover_from_corruption(self) -> dict[str, Any] | None:
        """Attempt to recover from corrupted save by loading backup.

        Returns:
            Save data from latest backup if found, None otherwise
        """
        log_warning("SaveManager", "Attempting recovery from backup...")

        # Find latest backup
        backups = sorted(
            self.save_dir.glob(f"*{BACKUP_SUFFIX}.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )

        for backup_path in backups:
            try:
                with open(backup_path, encoding="utf-8") as f:
                    backup_data: dict[str, Any] = json.load(f)

                if self._validate_checksum(backup_data):
                    log_info("SaveManager", f"Recovered from backup: {backup_path.name}")
                    return backup_data

            except Exception as e:
                logger.exception("Backup also corrupted: %s", e, exc_info=True)
                log_warning("SaveManager", f"Backup also corrupted: {e}")
                continue

        logger.error("No valid backup found during recovery")
        log_error("SaveManager", "No valid backup found, cannot recover")
        return None

    def _migrate_save(self, data: dict[str, Any], from_version: str) -> dict[str, Any]:
        """Migrate a save payload to the current format.

        Args:
            data: Loaded save data
            from_version: Version string from the save metadata

        Returns:
            Updated save data compatible with SAVE_VERSION
        """
        migrated = dict(data)
        meta = dict(migrated.get("_meta", {}))
        meta["version"] = SAVE_VERSION
        migrated["_meta"] = meta

        migrated[self.checksum_key] = self._compute_checksum(migrated)
        log_info("SaveManager", f"Migrated save {from_version} -> {SAVE_VERSION}")
        return migrated

    # ========================================================================
    # Utilities
    # ========================================================================

    def list_saves(self) -> list[Path]:
        """List all save files in save directory.

        Returns:
            List of save file paths
        """
        saves = list(self.save_dir.glob("*save_state*.json"))
        return sorted(saves, key=lambda p: p.stat().st_mtime, reverse=True)

    def create_checkpoint(self, game: Any, name: str = "") -> bool:
        """Create a checkpoint save (backup without overwriting main save).

        Args:
            game: Game instance to save
            name: Optional checkpoint name

        Returns:
            True if checkpoint created successfully
        """
        try:
            checkpoint_name = f"checkpoint_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            if name:
                checkpoint_name += f"_{name}"
            checkpoint_path = self.save_dir / f"{checkpoint_name}.json"

            save_data = self._serialize_game(game)
            save_data["_meta"] = {
                "version": SAVE_VERSION,
                "timestamp": datetime.now().isoformat(),
                "checkpoint": True,
            }
            save_data[self.checksum_key] = self._compute_checksum(save_data)

            with open(checkpoint_path, "w", encoding="utf-8") as f:
                json.dump(save_data, f, indent=2)

            log_info("SaveManager", f"Checkpoint created: {checkpoint_name}")
            return True

        except Exception as e:
            logger.exception("Checkpoint failed: %s", e, exc_info=True)
            log_error("SaveManager", f"Checkpoint failed: {e}")
            return False

    def get_save_stats(self) -> dict[str, Any]:
        """Get statistics about saves.

        Returns:
            Dictionary with save statistics
        """
        saves = self.list_saves()
        main_save = self.save_path if self.save_path.exists() else None

        return {
            "total_saves": len(saves),
            "main_save_exists": main_save is not None,
            "main_save_size": main_save.stat().st_size if main_save else 0,
            "last_save": main_save.stat().st_mtime if main_save else None,
            "backups_count": len(list(self.save_dir.glob(f"*{BACKUP_SUFFIX}.json"))),
        }


# ============================================================================
# Testing
# ============================================================================

if __name__ == "__main__":
    print("Testing SaveManager...\n")

    mgr = SaveManager("test_saves/", "test_save.json")

    # Test basic operations
    print(f"Save directory: {mgr.save_dir}")
    print(f"Save path: {mgr.save_path}")

    # Show stats
    stats = mgr.get_save_stats()
    print("\nSave statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")

    print("\nSaveManager ready for integration!")
