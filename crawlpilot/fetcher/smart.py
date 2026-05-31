"""
Smart Fetcher - Enhanced fetcher with anti-detection, content decoding,
and intelligent retry strategies.
"""

import gzip
import zlib
import io
from typing import Optional, Dict, Any, List

from .base import BaseFetcher
from .anti_detect import AntiDetectManager


class SmartFetcher(BaseFetcher):
    """Enhanced fetcher with anti-detection and content decoding."""

    def __init__(
        self,
        timeout: int = 30,
        max_retries: int = 3,
        retry_delay: float = 2.0,
        proxy: Optional[str] = None,
        anti_detect: bool = True,
        min_delay: float = 0.5,
        max_delay: float = 3.0,
        headers: Optional[Dict[str, str]] = None,
    ):
        """Initialize the smart fetcher.

        Args:
            timeout: Request timeout in seconds.
            max_retries: Maximum retry attempts.
            retry_delay: Base delay between retries.
            proxy: Optional proxy URL.
            anti_detect: Enable anti-detection features.
            min_delay: Minimum random delay.
            max_delay: Maximum random delay.
            headers: Additional custom headers.
        """
        super().__init__(timeout, max_retries, retry_delay, proxy, headers)
        self.anti_detect_enabled = anti_detect
        self.anti_detect = AntiDetectManager(
            rotate_ua=True,
            random_delay=True,
            min_delay=min_delay,
            max_delay=max_delay,
        )
        self._visited: set = set()
        self._failed: set = set()

    def fetch(self, url: str, method: str = "GET",
              data: Optional[bytes] = None,
              extra_headers: Optional[Dict[str, str]] = None,
              skip_delay: bool = False) -> Dict[str, Any]:
        """Fetch a URL with anti-detection.

        Args:
            url: Target URL.
            method: HTTP method.
            data: Request body.
            extra_headers: Additional headers.
            skip_delay: Skip anti-detection delay.

        Returns:
            Fetch result dictionary.
        """
        if not skip_delay and self.anti_detect_enabled:
            self.anti_detect.wait()

        anti_headers = self.anti_detect.get_headers(url) if self.anti_detect_enabled else {}
        all_headers = {**anti_headers, **(extra_headers or {})}

        result = super().fetch(url, method, data, all_headers)

        # Decode content if compressed
        if result["content"] and result.get("error") is None:
            result["content"] = self._decode_content(
                result["content"],
                result["headers"].get("Content-Encoding", ""),
            )

        # Track visited and failed URLs
        if result.get("error") is None:
            self._visited.add(self.normalize_url(url))
        else:
            self._failed.add(url)

        # Adaptive delay based on status
        if self.anti_detect_enabled and result["status_code"] in (429, 403, 503):
            self.anti_detect.adaptive_delay(result["status_code"])

        return result

    def fetch_page(self, url: str, encoding: Optional[str] = None) -> Dict[str, Any]:
        """Fetch a page and return decoded text content.

        Args:
            url: Target URL.
            encoding: Force a specific encoding.

        Returns:
            Dict with 'text', 'url', 'status_code', 'error', 'elapsed'.
        """
        result = self.fetch(url)
        text = ""
        if result["content"] and result.get("error") is None:
            if encoding:
                text = result["content"].decode(encoding, errors="replace")
            else:
                # Auto-detect encoding from Content-Type or use UTF-8
                ct = result.get("content_type", "")
                charset = "utf-8"
                if "charset=" in ct:
                    charset = ct.split("charset=")[1].split(";")[0].strip()
                try:
                    text = result["content"].decode(charset)
                except (UnicodeDecodeError, LookupError):
                    text = result["content"].decode("utf-8", errors="replace")

        return {
            "text": text,
            "url": result.get("url", url),
            "status_code": result["status_code"],
            "error": result.get("error"),
            "elapsed": result["elapsed"],
            "size": result["size"],
        }

    def _decode_content(self, content: bytes, encoding: str) -> bytes:
        """Decode compressed content."""
        if not encoding:
            return content
        try:
            if encoding.lower() == "gzip":
                return gzip.decompress(content)
            elif encoding.lower() == "deflate":
                return zlib.decompress(content)
            elif encoding.lower() == "br":
                import bz2
                return bz2.decompress(content)
        except Exception:
            pass
        return content

    def is_visited(self, url: str) -> bool:
        """Check if URL has been visited."""
        return self.normalize_url(url) in self._visited

    def is_failed(self, url: str) -> bool:
        """Check if URL has failed."""
        return url in self._failed

    @property
    def visited_count(self) -> int:
        """Number of successfully visited URLs."""
        return len(self._visited)

    @property
    def failed_count(self) -> int:
        """Number of failed URLs."""
        return len(self._failed)

    @property
    def stats(self) -> Dict[str, Any]:
        """Return comprehensive statistics."""
        base_stats = super().stats
        base_stats.update({
            "visited_count": self.visited_count,
            "failed_count": self.failed_count,
            "anti_detect": self.anti_detect.stats if self.anti_detect_enabled else None,
        })
        return base_stats
