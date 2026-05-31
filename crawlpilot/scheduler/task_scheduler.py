"""
Task Scheduler - Orchestrate crawl tasks with URL queue, rate limiting,
and checkpoint support.
"""

import time
from typing import Optional, List, Dict, Any, Callable

from .url_queue import URLQueue
from .rate_limiter import RateLimiter
from .checkpoint import CheckpointManager


class TaskScheduler:
    """Orchestrate crawl tasks with scheduling capabilities."""

    def __init__(
        self,
        max_urls: int = 100,
        max_depth: int = 3,
        same_domain: bool = True,
        requests_per_second: float = 2.0,
        checkpoint_dir: Optional[str] = None,
        on_progress: Optional[Callable] = None,
    ):
        """Initialize task scheduler.

        Args:
            max_urls: Maximum URLs to crawl.
            max_depth: Maximum crawl depth.
            same_domain: Restrict crawling to same domain.
            requests_per_second: Request rate limit.
            checkpoint_dir: Directory for checkpoint files.
            on_progress: Progress callback function.
        """
        self.max_urls = max_urls
        self.max_depth = max_depth
        self.same_domain = same_domain
        self.url_queue = URLQueue(max_size=max_urls * 10)
        self.rate_limiter = RateLimiter(requests_per_second=requests_per_second)
        self.checkpoint = CheckpointManager(checkpoint_dir or ".crawlpilot_checkpoints")
        self.on_progress = on_progress

        self._start_time = 0
        self._results: List[Dict[str, Any]] = []
        self._errors: List[Dict[str, Any]] = []
        self._base_domain = ""
        self._crawled_count = 0

    def start(self, seed_urls: List[str]):
        """Start a crawl with seed URLs.

        Args:
            seed_urls: Initial URLs to crawl.
        """
        self._start_time = time.time()
        self._results = []
        self._errors = []
        self._crawled_count = 0

        if seed_urls:
            from urllib.parse import urlparse
            self._base_domain = urlparse(seed_urls[0]).netloc

            for url in seed_urls:
                self.url_queue.push(url, priority=0)

    def get_next_url(self) -> Optional[str]:
        """Get the next URL to crawl.

        Returns:
            Next URL or None if done.
        """
        if self._crawled_count >= self.max_urls:
            return None

        while True:
            url = self.url_queue.pop()
            if url is None:
                return None

            if self.same_domain:
                from urllib.parse import urlparse
                domain = urlparse(url).netloc
                if domain != self._base_domain:
                    continue

            if not self.url_queue.is_visited(url):
                return url

        return None

    def add_url(self, url: str, priority: int = 1):
        """Add a discovered URL to the queue."""
        self.url_queue.push(url, priority=priority)

    def record_result(self, url: str, data: Dict[str, Any]):
        """Record a successful crawl result."""
        self.url_queue.mark_visited(url)
        self._results.append({"url": url, **data})
        self._crawled_count += 1

        if self.on_progress:
            self.on_progress(self._crawled_count, self.max_urls, url)

    def record_error(self, url: str, error: str):
        """Record a crawl error."""
        self.url_queue.mark_failed(url)
        self._errors.append({"url": url, "error": error})
        self._crawled_count += 1

    def wait_for_rate_limit(self) -> float:
        """Wait for rate limit clearance."""
        return self.rate_limiter.acquire()

    def save_checkpoint(self, name: str = "crawl"):
        """Save current crawl state."""
        state = {
            "base_domain": self._base_domain,
            "crawled_count": self._crawled_count,
            "results_count": len(self._results),
            "errors_count": len(self._errors),
            "queue": self.url_queue.to_dict(),
            "rate_limiter": self.rate_limiter.stats,
        }
        self.checkpoint.save(state, name)

    def load_checkpoint(self, name: str = "crawl") -> bool:
        """Load crawl state from checkpoint."""
        state = self.checkpoint.load(name)
        if state:
            self._base_domain = state.get("base_domain", "")
            self._crawled_count = state.get("crawled_count", 0)
            return True
        return False

    @property
    def is_done(self) -> bool:
        """Check if crawling is complete."""
        return self._crawled_count >= self.max_urls or self.url_queue.size == 0

    @property
    def progress(self) -> float:
        """Crawl progress as percentage."""
        if self.max_urls == 0:
            return 100.0
        return min(100.0, self._crawled_count / self.max_urls * 100)

    @property
    def elapsed(self) -> float:
        """Elapsed time in seconds."""
        if self._start_time == 0:
            return 0
        return time.time() - self._start_time

    @property
    def stats(self) -> Dict[str, Any]:
        """Comprehensive crawl statistics."""
        return {
            "crawled_count": self._crawled_count,
            "max_urls": self.max_urls,
            "progress": f"{self.progress:.1f}%",
            "elapsed": round(self.elapsed, 1),
            "elapsed_formatted": self._format_time(self.elapsed),
            "speed": round(self._crawled_count / max(self.elapsed, 0.1), 2),
            "results_count": len(self._results),
            "errors_count": len(self._errors),
            "queue": self.url_queue.to_dict(),
            "rate_limiter": self.rate_limiter.stats,
        }

    @staticmethod
    def _format_time(seconds: float) -> str:
        """Format seconds to human-readable string."""
        if seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            return f"{seconds / 60:.1f}m"
        else:
            return f"{seconds / 3600:.1f}h"
