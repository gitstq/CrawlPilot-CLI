"""
Article Extractor - Extract article content from web pages.
"""

import re
from typing import Optional, Dict, Any, List
from ..parser.html_parser import HTMLNode
from ..parser.element_locator import ElementLocator


class ArticleExtractor:
    """Extract article/main content from web pages."""

    def __init__(self, root: HTMLNode, base_url: str = ""):
        """Initialize article extractor.

        Args:
            root: Root HTMLNode of parsed DOM.
            base_url: Base URL for resolving relative links.
        """
        self.root = root
        self.base_url = base_url
        self.locator = ElementLocator(root)

    def extract_article(self) -> Dict[str, Any]:
        """Extract the main article content from the page.

        Returns:
            Dict with title, author, date, content, summary, word_count, etc.
        """
        article_node = self._find_article_node()
        if not article_node:
            article_node = self.root.find("body") or self.root

        title = self._extract_title()
        author = self._extract_author(article_node)
        date = self._extract_date(article_node)
        content = self._extract_content(article_node)
        summary = self._generate_summary(content)
        images = self._extract_article_images(article_node)

        return {
            "title": title,
            "author": author,
            "publish_date": date,
            "content": content,
            "summary": summary,
            "word_count": len(content.split()),
            "char_count": len(content),
            "images": images,
            "reading_time": max(1, len(content.split()) // 200),
        }

    def _find_article_node(self) -> Optional[HTMLNode]:
        """Find the main article content node."""
        # Try article tag
        article = self.root.find("article")
        if article:
            return article

        # Try common content class/id patterns
        content_patterns = [
            {"class_name": "article-content"},
            {"class_name": "post-content"},
            {"class_name": "entry-content"},
            {"class_name": "content-body"},
            {"attrs": {"role": "article"}},
        ]
        for pattern in content_patterns:
            node = self.root.find_all(**pattern)
            if node:
                return node[0]

        # Use locator's article detection
        return self.locator.find_article_body()

    def _extract_title(self) -> str:
        """Extract article title."""
        # Try og:title first
        for meta in self.root.find_all("meta"):
            if meta.get_attr("property") == "og:title":
                return meta.get_attr("content", "")

        # Try h1
        h1 = self.root.find("h1")
        if h1:
            return h1.get_text_stripped()

        # Try title tag
        title = self.root.find("title")
        if title:
            return title.get_text_stripped()

        return ""

    def _extract_author(self, node: HTMLNode) -> str:
        """Extract article author."""
        # Check meta tags
        for meta in self.root.find_all("meta"):
            name = meta.get_attr("name", "")
            prop = meta.get_attr("property", "")
            if name in ("author", "dc.creator") or prop == "article:author":
                return meta.get_attr("content", "")

        # Check common author class patterns
        for pattern in ["author", "byline", "writer", "poster"]:
            author_node = node.find(class_name=pattern)
            if author_node:
                return author_node.get_text_stripped()

        return ""

    def _extract_date(self, node: HTMLNode) -> str:
        """Extract article publish date."""
        # Check meta tags
        for meta in self.root.find_all("meta"):
            name = meta.get_attr("name", "")
            prop = meta.get_attr("property", "")
            if name in ("date", "publish-date", "dc.date") or prop in ("article:published_time", "og:article:published_time"):
                return meta.get_attr("content", "")

        # Check time element
        time_node = node.find("time")
        if time_node:
            return time_node.get_attr("datetime", "") or time_node.get_text_stripped()

        # Check date class patterns
        for pattern in ["date", "publish-date", "post-date", "time"]:
            date_node = node.find(class_name=pattern)
            if date_node:
                return date_node.get_text_stripped()

        return ""

    def _extract_content(self, node: HTMLNode) -> str:
        """Extract clean article text content."""
        paragraphs = []
        for p in node.find_all("p"):
            text = p.get_text_stripped()
            if len(text) > 20:  # Filter out short fragments
                paragraphs.append(text)

        return "\n\n".join(paragraphs)

    def _generate_summary(self, content: str, max_sentences: int = 3) -> str:
        """Generate a simple extractive summary."""
        sentences = re.split(r'[.!?。！？]+', content)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 30]

        # Take first N meaningful sentences
        summary_sentences = sentences[:max_sentences]
        return ". ".join(summary_sentences) + "." if summary_sentences else ""

    def _extract_article_images(self, node: HTMLNode) -> List[Dict[str, str]]:
        """Extract images from the article."""
        images = []
        for img in node.find_all("img"):
            src = img.get_attr("src", "")
            alt = img.get_attr("alt", "")
            if src:
                if self.base_url and not src.startswith(("http", "data:")):
                    from urllib.parse import urljoin
                    src = urljoin(self.base_url, src)
                images.append({"src": src, "alt": alt})
        return images
