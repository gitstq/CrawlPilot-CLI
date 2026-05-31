"""
Progress Display - Terminal progress bar and status display.
"""

import sys
import time
from .theme import ThemeManager


class ProgressDisplay:
    """Terminal progress bar and crawl status display."""

    BAR_CHARS = "█▓▒░ "
    SPINNER_CHARS = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"

    def __init__(self, theme: str = "dark"):
        """Initialize progress display.

        Args:
            theme: Color theme name.
        """
        self.theme = ThemeManager(theme)
        self._spinner_index = 0
        self._last_update = 0
        self._enabled = sys.stdout.isatty()

    def progress_bar(self, current: int, total: int,
                     prefix: str = "", width: int = 30) -> str:
        """Generate a progress bar string.

        Args:
            current: Current progress value.
            total: Total value.
            prefix: Text prefix.
            width: Bar width in characters.

        Returns:
            Formatted progress bar string.
        """
        if total == 0:
            pct = 100.0
        else:
            pct = current / total * 100

        filled = int(width * current / max(total, 1))
        bar = self.BAR_CHARS[0] * filled + self.BAR_CHARS[3] * (width - filled)

        return (
            f"{self.theme.primary(prefix)} "
            f"[{self.theme.success(bar)}] "
            f"{self.theme.bold(f'{pct:5.1f}%')} "
            f"({current}/{total})"
        )

    def spinner(self, text: str = "") -> str:
        """Get current spinner frame."""
        char = self.SPINNER_CHARS[self._spinner_index % len(self.SPINNER_CHARS)]
        self._spinner_index += 1
        return f"{self.theme.primary(char)} {text}"

    def status_line(self, crawled: int, total: int, errors: int,
                   speed: float, elapsed: float, url: str = "") -> str:
        """Generate a status line.

        Args:
            crawled: Number of URLs crawled.
            total: Maximum URLs.
            errors: Number of errors.
            speed: URLs per second.
            elapsed: Elapsed time in seconds.
            url: Current URL being processed.

        Returns:
            Formatted status line.
        """
        parts = [
            self.theme.primary("🌐 CrawlPilot"),
            f"│ {self.theme.success(str(crawled))}/{total} crawled",
        ]

        if errors > 0:
            parts.append(f"│ {self.theme.error(str(errors))} errors")

        parts.append(f"│ {self.theme.info(f'{speed:.1f}')} url/s")
        parts.append(f"│ {self.theme.dim(self._format_time(elapsed))}")

        if url:
            short_url = url[:60] + "..." if len(url) > 60 else url
            parts.append(f"\n  {self.theme.dim('→')} {short_url}")

        return " ".join(parts)

    def stats_table(self, stats: dict) -> str:
        """Generate a statistics table.

        Args:
            stats: Statistics dictionary.

        Returns:
            Formatted table string.
        """
        lines = [
            f"\n{self.theme.bold('═══ Crawl Statistics ═══')}",
            f"  {self.theme.primary('Crawled:')}     {stats.get('crawled_count', 0)} / {stats.get('max_urls', 0)}",
            f"  {self.theme.primary('Progress:')}     {stats.get('progress', '0%')}",
            f"  {self.theme.primary('Elapsed:')}      {stats.get('elapsed_formatted', '0s')}",
            f"  {self.theme.primary('Speed:')}        {stats.get('speed', 0)} url/s",
            f"  {self.theme.primary('Results:')}      {stats.get('results_count', 0)}",
            f"  {self.theme.primary('Errors:')}       {stats.get('errors_count', 0)}",
            f"  {self.theme.primary('Queue:')}        {stats.get('queue', {}).get('queue_size', 0)} pending",
        ]
        return "\n".join(lines)

    def clear_line(self):
        """Clear the current terminal line."""
        if self._enabled:
            sys.stdout.write("\r\033[K")
            sys.stdout.flush()

    def _format_time(self, seconds: float) -> str:
        """Format seconds to human-readable string."""
        if seconds < 60:
            return f"{seconds:.0f}s"
        elif seconds < 3600:
            return f"{seconds / 60:.0f}m {seconds % 60:.0f}s"
        else:
            hours = int(seconds / 3600)
            minutes = int((seconds % 3600) / 60)
            return f"{hours}h {minutes}m"
