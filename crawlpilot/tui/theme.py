"""
Theme Manager - Terminal color themes for TUI display.
"""

import os
import sys


class ThemeManager:
    """Manage terminal color themes."""

    THEMES = {
        "dark": {
            "primary": "\033[36m",      # Cyan
            "secondary": "\033[33m",    # Yellow
            "success": "\033[32m",      # Green
            "error": "\033[31m",        # Red
            "warning": "\033[35m",      # Magenta
            "info": "\033[34m",         # Blue
            "bold": "\033[1m",
            "dim": "\033[2m",
            "reset": "\033[0m",
            "bg_primary": "\033[46m",
            "bg_success": "\033[42m",
            "bg_error": "\033[41m",
        },
        "light": {
            "primary": "\033[34m",       # Blue
            "secondary": "\033[35m",     # Magenta
            "success": "\033[32m",       # Green
            "error": "\033[31m",         # Red
            "warning": "\033[33m",       # Yellow
            "info": "\033[36m",          # Cyan
            "bold": "\033[1m",
            "dim": "\033[2m",
            "reset": "\033[0m",
            "bg_primary": "\033[44m",
            "bg_success": "\033[42m",
            "bg_error": "\033[41m",
        },
        "mono": {
            "primary": "",
            "secondary": "",
            "success": "",
            "error": "",
            "warning": "",
            "info": "",
            "bold": "\033[1m",
            "dim": "\033[2m",
            "reset": "\033[0m",
            "bg_primary": "",
            "bg_success": "",
            "bg_error": "",
        },
    }

    def __init__(self, theme: str = "dark"):
        """Initialize theme manager.

        Args:
            theme: Theme name ('dark', 'light', 'mono').
        """
        self.theme_name = theme
        self.colors = self.THEMES.get(theme, self.THEMES["dark"])
        self._no_color = os.environ.get("NO_COLOR", "") != "" or not sys.stdout.isatty()

    @property
    def c(self) -> dict:
        """Get current color map."""
        if self._no_color:
            return {k: "" for k in self.colors}
        return self.colors

    def style(self, text: str, color_key: str) -> str:
        """Apply a color style to text."""
        return f"{self.c.get(color_key, '')}{text}{self.c['reset']}"

    def primary(self, text: str) -> str:
        return self.style(text, "primary")

    def secondary(self, text: str) -> str:
        return self.style(text, "secondary")

    def success(self, text: str) -> str:
        return self.style(text, "success")

    def error(self, text: str) -> str:
        return self.style(text, "error")

    def warning(self, text: str) -> str:
        return self.style(text, "warning")

    def info(self, text: str) -> str:
        return self.style(text, "info")

    def bold(self, text: str) -> str:
        return self.style(text, "bold")

    def dim(self, text: str) -> str:
        return self.style(text, "dim")
