"""
Dashboard - TUI dashboard for real-time crawl monitoring.
"""

import sys
import time
from typing import Optional, Dict, Any, Callable

from .progress import ProgressDisplay
from .theme import ThemeManager


class Dashboard:
    """Terminal dashboard for real-time crawl monitoring."""

    def __init__(self, theme: str = "dark", show_progress: bool = True):
        """Initialize dashboard.

        Args:
            theme: Color theme name.
            show_progress: Whether to show progress bar.
        """
        self.theme = ThemeManager(theme)
        self.progress = ProgressDisplay(theme)
        self.show_progress = show_progress
        self._enabled = sys.stdout.isatty()
        self._last_lines = 0

    def banner(self) -> str:
        """Generate CrawlPilot banner."""
        return f"""
{self.theme.primary('╔══════════════════════════════════════════════════════════╗')}
{self.theme.primary('║')}  {self.theme.bold('🚀 CrawlPilot-CLI')}  {self.theme.dim('v1.0.0')}                              {self.theme.primary('║')}
{self.theme.primary('║')}  {self.theme.dim('Lightweight Adaptive Intelligent Web Crawling Engine')}    {self.theme.primary('║')}
{self.theme.primary('╚══════════════════════════════════════════════════════════╝')}
"""

    def print_banner(self):
        """Print the banner to stdout."""
        print(self.banner())

    def update(self, stats: Dict[str, Any], current_url: str = ""):
        """Update the dashboard display.

        Args:
            stats: Current crawl statistics.
            current_url: Currently processing URL.
        """
        if not self._enabled or not self.show_progress:
            return

        self.progress.clear_line()

        crawled = stats.get("crawled_count", 0)
        total = stats.get("max_urls", 1)
        errors = stats.get("errors_count", 0)
        speed = stats.get("speed", 0)
        elapsed = stats.get("elapsed", 0)

        bar = self.progress.progress_bar(crawled, total, prefix="Crawling")
        status = self.progress.status_line(crawled, total, errors, speed, elapsed, current_url)

        sys.stdout.write(f"\r{bar}  {status}")
        sys.stdout.flush()

    def print_start(self, urls: list, config: dict):
        """Print crawl start information."""
        print(f"\n{self.theme.primary('🎯 Target URLs:')}")
        for url in urls[:5]:
            print(f"  {self.theme.info('→')} {url}")
        if len(urls) > 5:
            print(f"  {self.theme.dim(f'  ... and {len(urls) - 5} more')}")

        print(f"\n{self.theme.primary('⚙️  Configuration:')}")
        print(f"  Max URLs:    {config.get('max_urls', 100)}")
        print(f"  Max Depth:   {config.get('max_depth', 3)}")
        print(f"  Same Domain: {config.get('same_domain', True)}")
        print(f"  Rate Limit:  {config.get('requests_per_second', 2.0)} req/s")
        print(f"  Output:      {config.get('output_dir', '.')}")
        print(f"\n{self.theme.success('🚀 Starting crawl...')}\n")

    def print_result(self, url: str, status: int, size: int, elapsed: float):
        """Print a single crawl result."""
        status_color = "success" if 200 <= status < 300 else "error"
        size_str = self._format_size(size)
        print(
            f"  {self.theme.success('✓') if 200 <= status < 300 else self.theme.error('✗')} "
            f"{self.theme.dim(f'[{status}]')} "
            f"{self.theme.info(size_str)} "
            f"{self.theme.dim(f'({elapsed:.2f}s)')} "
            f"{url[:70]}"
        )

    def print_error(self, url: str, error: str):
        """Print a crawl error."""
        print(f"  {self.theme.error('✗')} {self.theme.dim('[ERR]')} {url[:60]} - {self.theme.error(error)}")

    def print_summary(self, stats: Dict[str, Any]):
        """Print final crawl summary."""
        print(self.progress.stats_table(stats))

    def print_extracted(self, data_type: str, count: int):
        """Print extraction result."""
        print(f"  {self.theme.success('📦')} Extracted {self.theme.bold(str(count))} {data_type}")

    def finish(self):
        """Finish dashboard display (clear line)."""
        if self._enabled:
            self.progress.clear_line()
            print()

    def _format_size(self, size: int) -> str:
        """Format byte size to human-readable."""
        if size < 1024:
            return f"{size}B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f}KB"
        else:
            return f"{size / (1024 * 1024):.1f}MB"
