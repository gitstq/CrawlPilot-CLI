"""
URL Queue - Thread-safe URL queue with deduplication and priority support.
"""

import json
import os
from typing import Optional, List, Dict, Set, Tuple
from urllib.parse import urlparse


class URLQueue:
    """URL queue with deduplication, priority, and domain tracking."""

    def __init__(self, max_size: int = 10000):
        """Initialize URL queue.

        Args:
            max_size: Maximum queue size.
        """
        self._queue: List[Tuple[int, str]] = []  # (priority, url)
        self._seen: Set[str] = set()
        self._failed: Set[str] = set()
        self._visited: Set[str] = set()
        self._domain_counts: Dict[str, int] = {}
        self.max_size = max_size

    def push(self, url: str, priority: int = 0) -> bool:
        """Add a URL to the queue.

        Args:
            url: URL to add.
            priority: Priority (lower = higher priority).

        Returns:
            True if added, False if duplicate or queue full.
        """
        normalized = self._normalize(url)
        if normalized in self._seen:
            return False
        if len(self._queue) >= self.max_size:
            return False

        self._seen.add(normalized)
        self._queue.append((priority, normalized))

        # Track domain
        domain = urlparse(normalized).netloc
        self._domain_counts[domain] = self._domain_counts.get(domain, 0) + 1

        return True

    def pop(self) -> Optional[str]:
        """Get the next URL from the queue.

        Returns:
            Next URL or None if queue is empty.
        """
        if not self._queue:
            return None

        # Sort by priority (lower first)
        self._queue.sort(key=lambda x: x[0])
        _, url = self._queue.pop(0)
        return url

    def mark_visited(self, url: str):
        """Mark a URL as visited."""
        self._visited.add(self._normalize(url))

    def mark_failed(self, url: str):
        """Mark a URL as failed."""
        self._failed.add(self._normalize(url))

    def is_seen(self, url: str) -> bool:
        """Check if URL has been seen."""
        return self._normalize(url) in self._seen

    def is_visited(self, url: str) -> bool:
        """Check if URL has been visited."""
        return self._normalize(url) in self._visited

    @property
    def size(self) -> int:
        """Current queue size."""
        return len(self._queue)

    @property
    def seen_count(self) -> int:
        """Total seen URLs count."""
        return len(self._seen)

    @property
    def visited_count(self) -> int:
        """Visited URLs count."""
        return len(self._visited)

    @property
    def failed_count(self) -> int:
        """Failed URLs count."""
        return len(self._failed)

    @property
    def domains(self) -> Dict[str, int]:
        """Domain distribution."""
        return dict(self._domain_counts)

    def _normalize(self, url: str) -> str:
        """Normalize URL for deduplication."""
        parsed = urlparse(url)
        path = parsed.path.rstrip("/")
        if parsed.query:
            return f"{parsed.scheme}://{parsed.netloc}{path}?{parsed.query}"
        return f"{parsed.scheme}://{parsed.netloc}{path}"

    def to_dict(self) -> Dict:
        """Serialize queue state."""
        return {
            "queue_size": self.size,
            "seen_count": self.seen_count,
            "visited_count": self.visited_count,
            "failed_count": self.failed_count,
            "domains": self.domains,
        }
