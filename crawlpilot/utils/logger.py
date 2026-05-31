"""
Logger - Lightweight logging utility with colored output.
"""

import sys
import os
from datetime import datetime
from typing import Optional


class Logger:
    """Lightweight logger with colored terminal output."""

    LEVELS = {
        "DEBUG": 0,
        "INFO": 1,
        "WARNING": 2,
        "ERROR": 3,
        "CRITICAL": 4,
    }

    COLORS = {
        "DEBUG": "\033[36m",      # Cyan
        "INFO": "\033[32m",       # Green
        "WARNING": "\033[33m",    # Yellow
        "ERROR": "\033[31m",      # Red
        "CRITICAL": "\033[35m",   # Magenta
        "RESET": "\033[0m",
    }

    EMOJIS = {
        "DEBUG": "🔍",
        "INFO": "ℹ️",
        "WARNING": "⚠️",
        "ERROR": "❌",
        "CRITICAL": "🔥",
    }

    def __init__(self, level: str = "INFO", log_file: Optional[str] = None):
        """Initialize logger.

        Args:
            level: Minimum log level.
            log_file: Optional file path for log output.
        """
        self.level = self.LEVELS.get(level.upper(), self.LEVELS["INFO"])
        self.log_file = log_file
        self._no_color = os.environ.get("NO_COLOR", "") != "" or not sys.stdout.isatty()

        if log_file:
            os.makedirs(os.path.dirname(log_file) or ".", exist_ok=True)

    def _log(self, level: str, message: str):
        """Internal log method."""
        if self.LEVELS[level] < self.level:
            return

        timestamp = datetime.now().strftime("%H:%M:%S")
        emoji = self.EMOJIS.get(level, "")

        if self._no_color:
            line = f"[{timestamp}] [{level}] {message}"
        else:
            color = self.COLORS.get(level, "")
            reset = self.COLORS["RESET"]
            line = f"{color}[{timestamp}] [{level}] {emoji} {message}{reset}"

        print(line, file=sys.stderr)

        if self.log_file:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] [{level}] {message}\n")

    def debug(self, message: str):
        self._log("DEBUG", message)

    def info(self, message: str):
        self._log("INFO", message)

    def warning(self, message: str):
        self._log("WARNING", message)

    def error(self, message: str):
        self._log("ERROR", message)

    def critical(self, message: str):
        self._log("CRITICAL", message)
