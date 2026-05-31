"""
Content Extractor - Extract structured data from HTML pages.
"""

import re
from typing import Optional, List, Dict, Any
from ..parser.html_parser import HTMLParser, HTMLNode


class ContentExtractor:
    """Extract structured content from parsed HTML."""

    def __init__(self, root: HTMLNode, base_url: str = ""):
        """Initialize content extractor.

        Args:
            root: Root HTMLNode of parsed DOM.
            base_url: Base URL for resolving relative links.
        """
        self.root = root
        self.base_url = base_url
        self.parser = HTMLParser()

    def extract_page_info(self) -> Dict[str, Any]:
        """Extract basic page information.

        Returns:
            Dict with title, description, keywords, og_tags, etc.
        """
        info = {
            "title": self.parser.get_title(self.root),
            "meta": self.parser.get_meta(self.root),
            "headings": self.parser.get_headings(self.root),
            "links": self.parser.get_links(self.root, self.base_url),
            "images": self.parser.get_images(self.root, self.base_url),
        }
        return info

    def extract_text_content(self, max_length: int = 0) -> str:
        """Extract clean text content from the page body.

        Args:
            max_length: Maximum text length (0 for unlimited).

        Returns:
            Clean text string.
        """
        body = self.root.find("body")
        if not body:
            body = self.root
        text = body.get_text(separator="\n")
        # Clean up whitespace
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        text = "\n".join(lines)
        if max_length and len(text) > max_length:
            text = text[:max_length] + "..."
        return text

    def extract_by_selector(self, selector: str) -> List[Dict[str, Any]]:
        """Extract elements matching a CSS selector.

        Args:
            selector: CSS selector string.

        Returns:
            List of dicts with tag, text, attrs, html.
        """
        elements = self.root.select(selector)
        results = []
        for elem in elements:
            results.append({
                "tag": elem.tag,
                "text": elem.get_text_stripped(),
                "attrs": elem.attrs,
                "html": self._node_to_html(elem),
            })
        return results

    def extract_links(self, domain_only: bool = False,
                      unique: bool = True) -> List[Dict[str, str]]:
        """Extract links from the page.

        Args:
            domain_only: Only return links from the same domain.
            unique: Deduplicate links.

        Returns:
            List of link dicts.
        """
        links = self.parser.get_links(self.root, self.base_url)
        if domain_only and self.base_url:
            from urllib.parse import urlparse
            base_domain = urlparse(self.base_url).netloc
            links = [l for l in links if urlparse(l.get("absolute_url", l["href"])).netloc == base_domain]

        if unique:
            seen = set()
            unique_links = []
            for link in links:
                url = link.get("absolute_url", link["href"])
                if url not in seen:
                    seen.add(url)
                    unique_links.append(link)
            links = unique_links

        return links

    def extract_emails(self) -> List[str]:
        """Extract email addresses from page text."""
        text = self.extract_text_content()
        pattern = r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
        emails = re.findall(pattern, text)
        return list(set(emails))

    def extract_phone_numbers(self) -> List[str]:
        """Extract phone numbers from page text."""
        text = self.extract_text_content()
        patterns = [
            r'\+?[\d\s\-\(\)]{7,15}',
            r'\d{3}[\-\s]?\d{3,4}[\-\s]?\d{4}',
        ]
        phones = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            phones.extend(matches)
        return list(set(phones))

    def _node_to_html(self, node: HTMLNode) -> str:
        """Convert a node back to HTML string."""
        if node.tag == "text":
            return node.text

        attrs_str = ""
        for k, v in node.attrs.items():
            attrs_str += f' {k}="{v}"'

        if node.is_void:
            return f"<{node.tag}{attrs_str}>"

        children_html = "".join(self._node_to_html(c) for c in node.children)
        return f"<{node.tag}{attrs_str}>{node.text}{children_html}</{node.tag}>"
