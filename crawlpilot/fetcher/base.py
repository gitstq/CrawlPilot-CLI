"""
Base Fetcher - Abstract base class for all fetcher implementations.
Provides the core interface for HTTP requests with retry logic and error handling.
"""

import time
import json
from typing import Optional, Dict, Any
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from urllib.parse import urlparse


class BaseFetcher:
    """Base HTTP fetcher with retry logic and error handling."""

    DEFAULT_HEADERS = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }

    def __init__(
        self,
        timeout: int = 30,
        max_retries: int = 3,
        retry_delay: float = 2.0,
        proxy: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None,
    ):
        """Initialize the base fetcher.

        Args:
            timeout: Request timeout in seconds.
            max_retries: Maximum number of retry attempts.
            retry_delay: Delay between retries in seconds.
            proxy: Optional proxy URL (e.g., "http://proxy:port").
            headers: Custom HTTP headers to merge with defaults.
        """
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.proxy = proxy
        self.headers = {**self.DEFAULT_HEADERS, **(headers or {})}
        self._request_count = 0
        self._total_bytes = 0

    def fetch(self, url: str, method: str = "GET",
              data: Optional[bytes] = None,
              extra_headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """Fetch a URL with retry logic.

        Args:
            url: The URL to fetch.
            method: HTTP method (GET, POST, etc.).
            data: Request body data for POST requests.
            extra_headers: Additional headers for this request.

        Returns:
            Dict with keys: url, status_code, headers, content, error, elapsed.
        """
        merged_headers = {**self.headers, **(extra_headers or {})}
        last_error = None

        for attempt in range(1, self.max_retries + 1):
            start_time = time.time()
            try:
                req = Request(url, data=data, headers=merged_headers, method=method)

                if self.proxy:
                    req.set_proxy(self.proxy, "http")
                    req.set_proxy(self.proxy, "https")

                with urlopen(req, timeout=self.timeout) as resp:
                    content = resp.read()
                    elapsed = time.time() - start_time

                    self._request_count += 1
                    self._total_bytes += len(content)

                    return {
                        "url": resp.url,
                        "status_code": resp.status,
                        "headers": dict(resp.headers),
                        "content": content,
                        "content_type": resp.headers.get("Content-Type", ""),
                        "error": None,
                        "elapsed": round(elapsed, 3),
                        "size": len(content),
                        "attempt": attempt,
                    }

            except HTTPError as e:
                elapsed = time.time() - start_time
                last_error = f"HTTP {e.code}: {e.reason}"
                if e.code in (403, 404, 410):
                    return {
                        "url": url,
                        "status_code": e.code,
                        "headers": {},
                        "content": b"",
                        "content_type": "",
                        "error": last_error,
                        "elapsed": round(elapsed, 3),
                        "size": 0,
                        "attempt": attempt,
                    }
            except URLError as e:
                last_error = f"URL Error: {e.reason}"
            except Exception as e:
                last_error = f"Error: {str(e)}"

            if attempt < self.max_retries:
                delay = self.retry_delay * attempt
                time.sleep(delay)

        return {
            "url": url,
            "status_code": 0,
            "headers": {},
            "content": b"",
            "content_type": "",
            "error": last_error or "Max retries exceeded",
            "elapsed": 0,
            "size": 0,
            "attempt": self.max_retries,
        }

    def fetch_batch(self, urls: list, delay: float = 1.0) -> list:
        """Fetch multiple URLs sequentially with delay.

        Args:
            urls: List of URLs to fetch.
            delay: Delay between requests in seconds.

        Returns:
            List of fetch result dictionaries.
        """
        results = []
        for url in urls:
            result = self.fetch(url)
            results.append(result)
            if url != urls[-1]:
                time.sleep(delay)
        return results

    @property
    def stats(self) -> Dict[str, Any]:
        """Return fetcher statistics."""
        return {
            "request_count": self._request_count,
            "total_bytes": self._total_bytes,
            "total_mb": round(self._total_bytes / (1024 * 1024), 2),
        }

    def is_valid_url(self, url: str) -> bool:
        """Check if a URL is valid."""
        try:
            result = urlparse(url)
            return all([result.scheme in ("http", "https"), result.netloc])
        except Exception:
            return False

    def normalize_url(self, url: str) -> str:
        """Normalize a URL by removing fragments and trailing slashes."""
        parsed = urlparse(url)
        path = parsed.path.rstrip("/")
        return f"{parsed.scheme}://{parsed.netloc}{path}"
