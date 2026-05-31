"""
Anti-Detection Manager - Handles UA rotation, referer spoofing, request delay,
and other anti-detection strategies to avoid being blocked.
"""

import random
import time
from typing import Optional, Dict, List


class AntiDetectManager:
    """Manages anti-detection strategies for web crawling."""

    # Common User-Agent strings for rotation
    USER_AGENTS = [
        # Chrome on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
        # Chrome on macOS
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        # Firefox on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:126.0) Gecko/20100101 Firefox/126.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
        # Firefox on macOS
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:126.0) Gecko/20100101 Firefox/126.0",
        # Safari on macOS
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
        # Edge on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36 Edg/125.0.0.0",
        # Linux
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:126.0) Gecko/20100101 Firefox/126.0",
    ]

    # Common referer patterns
    REFERER_PATTERNS = [
        "https://www.google.com/search?q=",
        "https://www.bing.com/search?q=",
        "https://duckduckgo.com/?q=",
        "https://www.google.com/",
        "https://www.baidu.com/s?wd=",
    ]

    # Common accept languages
    ACCEPT_LANGUAGES = [
        "en-US,en;q=0.9",
        "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
        "zh-CN,zh;q=0.9,en;q=0.8",
        "ja,en-US;q=0.9,en;q=0.8",
        "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
        "de-DE,de;q=0.9,en-US;q=0.8,en;q=0.7",
        "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
        "es-ES,es;q=0.9,en-US;q=0.8,en;q=0.7",
    ]

    def __init__(
        self,
        rotate_ua: bool = True,
        random_delay: bool = True,
        min_delay: float = 0.5,
        max_delay: float = 3.0,
        spoof_referer: bool = True,
        respect_robots: bool = True,
    ):
        """Initialize anti-detection manager.

        Args:
            rotate_ua: Enable User-Agent rotation.
            random_delay: Enable random delay between requests.
            min_delay: Minimum delay in seconds.
            max_delay: Maximum delay in seconds.
            spoof_referer: Enable referer spoofing.
            respect_robots: Respect robots.txt (best effort).
        """
        self.rotate_ua = rotate_ua
        self.random_delay = random_delay
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.spoof_referer = spoof_referer
        self.respect_robots = respect_robots
        self._ua_index = random.randint(0, len(self.USER_AGENTS) - 1)
        self._request_count = 0
        self._blocked_count = 0

    def get_headers(self, url: Optional[str] = None) -> Dict[str, str]:
        """Generate anti-detection headers for a request.

        Args:
            url: Target URL for referer generation.

        Returns:
            Dict of HTTP headers.
        """
        headers = {}

        if self.rotate_ua:
            self._ua_index = random.randint(0, len(self.USER_AGENTS) - 1)
            headers["User-Agent"] = self.USER_AGENTS[self._ua_index]
        else:
            headers["User-Agent"] = self.USER_AGENTS[0]

        if self.spoof_referer and url:
            headers["Referer"] = self._generate_referer(url)

        headers["Accept-Language"] = random.choice(self.ACCEPT_LANGUAGES)
        headers["DNT"] = "1"
        headers["Sec-Fetch-Dest"] = "document"
        headers["Sec-Fetch-Mode"] = "navigate"
        headers["Sec-Fetch-Site"] = random.choice(["none", "same-origin", "cross-site"])
        headers["Sec-Fetch-User"] = "?1"
        headers["Cache-Control"] = "max-age=0"

        return headers

    def _generate_referer(self, url: str) -> str:
        """Generate a realistic referer header."""
        pattern = random.choice(self.REFERER_PATTERNS)
        if "search" in pattern:
            return pattern + "web+crawling"
        return pattern

    def wait(self) -> float:
        """Apply random delay between requests.

        Returns:
            Actual delay time in seconds.
        """
        if self.random_delay:
            delay = random.uniform(self.min_delay, self.max_delay)
        else:
            delay = (self.min_delay + self.max_delay) / 2
        time.sleep(delay)
        self._request_count += 1
        return delay

    def adaptive_delay(self, status_code: int) -> float:
        """Apply adaptive delay based on response status.

        Args:
            status_code: HTTP status code of the last response.

        Returns:
            Delay time in seconds.
        """
        if status_code == 429:
            self._blocked_count += 1
            return random.uniform(10, 30)
        elif status_code in (403, 503):
            self._blocked_count += 1
            return random.uniform(5, 15)
        elif status_code >= 500:
            return random.uniform(3, 8)
        return self.wait()

    def record_blocked(self):
        """Record a blocked/banned response."""
        self._blocked_count += 1

    @property
    def stats(self) -> Dict[str, any]:
        """Return anti-detection statistics."""
        return {
            "request_count": self._request_count,
            "blocked_count": self._blocked_count,
            "block_rate": (
                round(self._blocked_count / max(self._request_count, 1) * 100, 1)
            ),
            "current_ua_index": self._ua_index,
        }
