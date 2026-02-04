"""Centralized logging system for CONVIVIO game.

Provides structured logging across all game systems with levels:
- DEBUG: Detailed diagnostic information
- INFO: General informational messages
- WARNING: Warning messages (recoverable issues)
- ERROR: Error messages (serious issues)

Usage:
    from logger import log_info, log_warning, log_error, log_debug

    log_info("Game", "Game started")
    log_error("Systems", f"NPC system failed: {e}")
"""
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass



from datetime import datetime
from enum import Enum
import logging
from pathlib import Path
import sys
from typing import Any


class LogLevel(Enum):
    """Log level enumeration."""

    DEBUG = 0
    INFO = 1
    WARNING = 2
    ERROR = 3


# ============================================================================
# Global configuration
# ============================================================================

CURRENT_LEVEL = LogLevel.INFO  # Change to LogLevel.DEBUG for verbose logging
LOG_FILE: Path | None = Path("game.log")  # None to disable file logging
ENABLE_CONSOLE = True
ENABLE_FILE = True
MAX_LOG_SIZE = 10_000_000  # 10MB before rotation


# ============================================================================
# Logger Implementation
# ============================================================================


def _format_timestamp() -> str:
    """Return formatted current timestamp."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def _format_message(level: LogLevel, category: str, message: str) -> str:
    """Format log message with timestamp, level, and category."""
    return f"[{_format_timestamp()}] [{level.name:7}] [{category:15}] {message}"


def _should_log(level: LogLevel) -> bool:
    """Check if this log level should be output."""
    return level.value >= CURRENT_LEVEL.value


def _write_to_console(formatted_msg: str, level: LogLevel) -> None:
    """Write formatted message to console (stdout/stderr)."""
    if not ENABLE_CONSOLE:
        return

    output = sys.stderr if level in (LogLevel.WARNING, LogLevel.ERROR) else sys.stdout
    print(formatted_msg, file=output)


def _write_to_file(formatted_msg: str) -> None:
    """Write formatted message to log file."""
    if not ENABLE_FILE or LOG_FILE is None:
        return

    try:
        # Rotate log if too large
        if LOG_FILE.exists() and LOG_FILE.stat().st_size > MAX_LOG_SIZE:
            backup_path = LOG_FILE.with_stem(
                f"{LOG_FILE.stem}.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            )
            LOG_FILE.rename(backup_path)

        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(formatted_msg + "\n")
    except Exception as e:
        # Silently fail on file write errors to not crash the game
        # Print basic warning to stderr and the full traceback for diagnostics.
        print(f"Warning: Could not write to log file: {e}", file=sys.stderr)
        try:
            import traceback

            traceback.print_exc()
        except Exception:
            # If even traceback printing fails, swallow to avoid crashing the game
            pass


def _log(level: LogLevel, category: str, message: str) -> None:
    """Internal logging function."""
    if not _should_log(level):
        return

    formatted = _format_message(level, category, message)
    _write_to_console(formatted, level)
    _write_to_file(formatted)


# ============================================================================
# Public API
# ============================================================================


def log_debug(category: str, message: str) -> None:
    """Log debug message (most verbose)."""
    _log(LogLevel.DEBUG, category, message)


def log_info(category: str, message: str) -> None:
    """Log info message (general information)."""
    _log(LogLevel.INFO, category, message)


def log_warning(category: str, message: str) -> None:
    """Log warning message (recoverable issue)."""
    _log(LogLevel.WARNING, category, message)


def log_error(category: str, message: str) -> None:
    """Log error message (serious issue)."""
    _log(LogLevel.ERROR, category, message)


def set_level(level: LogLevel) -> None:
    """Set global log level."""
    global CURRENT_LEVEL
    CURRENT_LEVEL = level
    log_info("Logger", f"Log level set to {level.name}")


def set_file_output(enabled: bool, path: Path | None = None) -> None:
    """Enable/disable file logging."""
    global ENABLE_FILE, LOG_FILE
    ENABLE_FILE = enabled
    if path is not None:
        LOG_FILE = path
    log_info("Logger", f"File logging: {'enabled' if enabled else 'disabled'}")


def set_console_output(enabled: bool) -> None:
    """Enable/disable console logging."""
    global ENABLE_CONSOLE
    ENABLE_CONSOLE = enabled


def configure_python_logging(
    level: LogLevel | None = None, *, file_path: Path | None = None, console: bool | None = None
) -> None:
    """Configure the standard Python `logging` module to match this logger settings.

    This helps modules using `logging.getLogger(__name__)` to produce consistent
    output and to respect the global settings defined in this module.
    """
    lvl = level or CURRENT_LEVEL
    py_level = (
        logging.DEBUG
        if lvl == LogLevel.DEBUG
        else (
            logging.INFO
            if lvl == LogLevel.INFO
            else logging.WARNING if lvl == LogLevel.WARNING else logging.ERROR
        )
    )

    # Root logger config
    handlers: list[logging.Handler] = []

    use_console = ENABLE_CONSOLE if console is None else console
    use_file = ENABLE_FILE if file_path is None else (file_path is not None)

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] [%(name)15s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    if use_console:
        ch = logging.StreamHandler()
        ch.setLevel(py_level)
        ch.setFormatter(formatter)
        handlers.append(ch)

    if use_file and (file_path or LOG_FILE):
        fp = file_path or LOG_FILE
        if fp is not None:
            try:
                fh = logging.FileHandler(fp, encoding="utf-8")
                fh.setLevel(py_level)
                fh.setFormatter(formatter)
                handlers.append(fh)
            except Exception:
                # If file handler can't be created, fallback to console only
                pass

    logging.basicConfig(level=py_level, handlers=handlers)


# ============================================================================
# Utility functions for common logging patterns
# ============================================================================


def log_system_init(system_name: str) -> None:
    """Log system initialization."""
    log_info("Systems", f"[INIT] {system_name} initialized")


def log_system_update(system_name: str, dt: float, intents_count: int = 0) -> None:
    """Log system update."""
    msg = f"[UPDATE] {system_name} (dt={dt:.4f}s)"
    if intents_count > 0:
        msg += f" → {intents_count} intents"
    log_debug("Systems", msg)


def log_intent_emitted(system_name: str, intent_type: str, payload_keys: list) -> None:
    """Log intent emission."""
    keys_str = ", ".join(payload_keys) if payload_keys else "empty"
    log_debug("Intents", f"[EMIT] {system_name} → {intent_type} ({keys_str})")


def log_intent_applied(intent_type: str, handler_result: str = "ok") -> None:
    """Log intent application."""
    log_debug("Intents", f"[APPLY] {intent_type} → {handler_result}")


def log_state_mutation(attribute: str, old_value: Any, new_value: Any) -> None:
    """Log state mutation."""
    log_debug("State", f"[MUTATE] {attribute}: {old_value} → {new_value}")


def log_save(path: str, success: bool, size_bytes: int = 0) -> None:
    """Log save operation."""
    if success:
        log_info("Save", f"Saved to {path} ({size_bytes} bytes)")
    else:
        log_error("Save", f"Failed to save to {path}")


def log_load(path: str, success: bool, version: str = "") -> None:
    """Log load operation."""
    if success:
        version_str = f" (v{version})" if version else ""
        log_info("Load", f"Loaded from {path}{version_str}")
    else:
        log_error("Load", f"Failed to load from {path}")


# ============================================================================
# Testing
# ============================================================================

if __name__ == "__main__":
    # Quick test
    print("Testing logger...")
    log_debug("Test", "This is a debug message")
    log_info("Test", "This is an info message")
    log_warning("Test", "This is a warning message")
    log_error("Test", "This is an error message")
    print("\nLoggers work! Check game.log if file logging enabled.")
