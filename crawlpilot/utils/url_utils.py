"""
URL Utilities - URL parsing, normalization, and validation helpers.
"""

import re
from typing import Optional, List
from urllib.parse import urlparse, urljoin, urlunparse, parse_qs, urlencode


class URLUtils:
    """URL utility functions."""

    @staticmethod
    def is_valid(url: str) -> bool:
        """Check if URL is valid."""
        try:
            result = urlparse(url)
            return all([result.scheme in ("http", "https"), result.netloc])
        except Exception:
            return False

    @staticmethod
    def normalize(url: str, keep_fragment: bool = False,
                  keep_params: bool = True) -> str:
        """Normalize a URL.

        Args:
            url: URL to normalize.
            keep_fragment: Whether to keep URL fragment.
            keep_params: Whether to keep query parameters.

        Returns:
            Normalized URL string.
        """
        parsed = urlparse(url)
        path = parsed.path.rstrip("/")

        if not keep_fragment:
            fragment = ""
        else:
            fragment = parsed.fragment

        if not keep_params:
            query = ""
        else:
            query = parsed.query

        return urlunparse((parsed.scheme, parsed.netloc, path,
                           parsed.params, query, fragment))

    @staticmethod
    def resolve(base: str, relative: str) -> str:
        """Resolve a relative URL against a base URL."""
        return urljoin(base, relative)

    @staticmethod
    def get_domain(url: str) -> str:
        """Extract domain from URL."""
        return urlparse(url).netloc

    @staticmethod
    def get_base_url(url: str) -> str:
        """Get base URL (scheme + netloc)."""
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}"

    @staticmethod
    def is_same_domain(url1: str, url2: str) -> bool:
        """Check if two URLs share the same domain."""
        return URLUtils.get_domain(url1) == URLUtils.get_domain(url2)

    @staticmethod
    def is_subdomain(child: str, parent: str) -> bool:
        """Check if child URL is a subdomain of parent."""
        child_domain = URLUtils.get_domain(child)
        parent_domain = URLUtils.get_domain(parent)
        return child_domain == parent_domain or child_domain.endswith(f".{parent_domain}")

    @staticmethod
    def extract_params(url: str) -> dict:
        """Extract query parameters from URL."""
        return dict(parse_qs(urlparse(url).query))

    @staticmethod
    def remove_params(url: str, params_to_remove: List[str]) -> str:
        """Remove specific query parameters from URL."""
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        for p in params_to_remove:
            params.pop(p, None)
        new_query = urlencode(params, doseq=True) if params else ""
        return urlunparse((parsed.scheme, parsed.netloc, parsed.path,
                           parsed.params, new_query, parsed.fragment))

    @staticmethod
    def get_extension(url: str) -> str:
        """Get file extension from URL path."""
        path = urlparse(url).path
        ext = path.rsplit(".", 1)[-1] if "." in path else ""
        return ext.lower()

    @staticmethod
    def is_static_resource(url: str) -> bool:
        """Check if URL points to a static resource."""
        static_extensions = {
            "jpg", "jpeg", "png", "gif", "webp", "svg", "ico",
            "css", "js", "woff", "woff2", "ttf", "eot",
            "pdf", "zip", "rar", "gz", "tar",
            "mp3", "mp4", "avi", "mov", "wmv",
            "doc", "docx", "xls", "xlsx", "ppt", "pptx",
        }
        ext = URLUtils.get_extension(url)
        return ext in static_extensions

    @staticmethod
    def filter_urls(urls: list, same_domain: bool = True,
                    base_url: str = "", exclude_static: bool = True) -> list:
        """Filter URLs based on criteria.

        Args:
            urls: List of URLs to filter.
            same_domain: Only keep same-domain URLs.
            base_url: Base URL for domain comparison.
            exclude_static: Exclude static resource URLs.

        Returns:
            Filtered list of URLs.
        """
        filtered = []
        for url in urls:
            if not URLUtils.is_valid(url):
                continue
            if same_domain and base_url and not URLUtils.is_same_domain(url, base_url):
                continue
            if exclude_static and URLUtils.is_static_resource(url):
                continue
            filtered.append(url)
        return filtered
