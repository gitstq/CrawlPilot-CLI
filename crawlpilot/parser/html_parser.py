"""
HTML Parser - Lightweight HTML parsing engine using only Python stdlib.
Provides DOM-like tree structure for element traversal and extraction.
"""

import re
from typing import Optional, List, Dict, Any, Tuple
from html import unescape


class HTMLNode:
    """Represents a node in the HTML DOM tree."""

    VOID_ELEMENTS = frozenset([
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    ])

    def __init__(self, tag: str = "", attrs: Optional[Dict[str, str]] = None,
                 parent: Optional["HTMLNode"] = None):
        self.tag = tag.lower()
        self.attrs = attrs or {}
        self.parent = parent
        self.children: List["HTMLNode"] = []
        self.text = ""
        self.tail = ""

    @property
    def id(self) -> str:
        return self.attrs.get("id", "")

    @property
    def classes(self) -> List[str]:
        cls = self.attrs.get("class", "")
        return cls.split() if cls else []

    @property
    def is_void(self) -> bool:
        return self.tag in self.VOID_ELEMENTS

    def get_attr(self, name: str, default: str = "") -> str:
        return self.attrs.get(name, default)

    def has_attr(self, name: str) -> bool:
        return name in self.attrs

    def get_text(self, separator: str = "") -> str:
        """Get all text content recursively."""
        parts = []
        if self.text:
            parts.append(self.text)
        for child in self.children:
            parts.append(child.get_text(separator))
        return separator.join(parts)

    def get_text_stripped(self) -> str:
        """Get stripped text content."""
        return self.get_text().strip()

    def find_all(self, tag: Optional[str] = None,
                 class_name: Optional[str] = None,
                 attrs: Optional[Dict[str, str]] = None,
                 text_contains: Optional[str] = None,
                 recursive: bool = True) -> List["HTMLNode"]:
        """Find all matching descendant nodes.

        Args:
            tag: Tag name to match (None for any).
            class_name: CSS class to match.
            attrs: Attribute key-value pairs to match.
            text_contains: Text content substring to match.
            recursive: Search recursively.

        Returns:
            List of matching HTMLNode objects.
        """
        results = []
        self._find_recursive(results, tag, class_name, attrs, text_contains, recursive)
        return results

    def _find_recursive(self, results: list, tag, class_name, attrs, text_contains, recursive):
        if self._matches(tag, class_name, attrs, text_contains):
            results.append(self)
        if recursive:
            for child in self.children:
                child._find_recursive(results, tag, class_name, attrs, text_contains, recursive)

    def _matches(self, tag, class_name, attrs, text_contains) -> bool:
        if tag and self.tag != tag.lower():
            return False
        if class_name and class_name not in self.classes:
            return False
        if attrs:
            for k, v in attrs.items():
                if self.attrs.get(k) != v:
                    return False
        if text_contains and text_contains not in self.get_text():
            return False
        return True

    def find(self, tag: Optional[str] = None, class_name: Optional[str] = None,
             attrs: Optional[Dict[str, str]] = None) -> Optional["HTMLNode"]:
        """Find first matching descendant node."""
        results = self.find_all(tag, class_name, attrs)
        return results[0] if results else None

    def select(self, css_selector: str) -> List["HTMLNode"]:
        """Simple CSS selector support.

        Supports: tag, .class, #id, tag.class, tag#id, [attr], [attr=value]
        """
        return self._parse_simple_selector(css_selector)

    def _parse_simple_selector(self, selector: str) -> List["HTMLNode"]:
        """Parse a simple CSS selector."""
        selector = selector.strip()

        # Handle descendant combinator (space)
        if " " in selector and not any(c in selector for c in [">", "+", "~"]):
            parts = selector.split(None, 1)
            first_results = self._match_single_selector(parts[0])
            results = []
            for node in first_results:
                results.extend(node._parse_simple_selector(parts[1]))
            return results

        return self._match_single_selector(selector)

    def _match_single_selector(self, selector: str) -> List["HTMLNode"]:
        """Match a single CSS selector component."""
        tag = None
        class_names = []
        elem_id = None
        attr_filters = {}

        # Parse selector parts
        s = selector
        # Extract [attr=value]
        attr_matches = re.findall(r'\[([^\]=]+)(?:=([^\]]+))?\]', s)
        for attr_name, attr_val in attr_matches:
            attr_filters[attr_name] = attr_val.strip('"\'')
            s = re.sub(r'\[[^\]]+\]', '', s)

        # Extract #id
        id_match = re.search(r'#([\w-]+)', s)
        if id_match:
            elem_id = id_match.group(1)
            s = s.replace(f"#{elem_id}", "")

        # Extract .class
        class_matches = re.findall(r'\.([\w-]+)', s)
        class_names = class_matches
        for cls in class_names:
            s = s.replace(f".{cls}", "")

        # Remaining is tag
        tag = s.strip() if s.strip() else None

        # Find matching nodes
        results = []
        for node in self._iter_descendants():
            match = True
            if tag and node.tag != tag.lower():
                match = False
            if class_names and not all(c in node.classes for c in class_names):
                match = False
            if elem_id and node.id != elem_id:
                match = False
            if attr_filters:
                for k, v in attr_filters.items():
                    if v and node.attrs.get(k) != v:
                        match = False
                    elif not v and not node.has_attr(k):
                        match = False
            if match:
                results.append(node)
        return results

    def _iter_descendants(self) -> List["HTMLNode"]:
        """Iterate all descendants."""
        result = []
        for child in self.children:
            result.append(child)
            result.extend(child._iter_descendants())
        return result

    def to_dict(self) -> Dict[str, Any]:
        """Serialize node to dictionary."""
        d = {"tag": self.tag}
        if self.attrs:
            d["attrs"] = self.attrs
        if self.text:
            d["text"] = self.text
        if self.children:
            d["children"] = [c.to_dict() for c in self.children]
        return d

    def __repr__(self) -> str:
        attrs_str = " ".join(f'{k}="{v}"' for k, v in self.attrs.items())
        if attrs_str:
            return f"<{self.tag} {attrs_str}>"
        return f"<{self.tag}>"


class HTMLParser:
    """Lightweight HTML parser that builds a DOM tree."""

    TAG_OPEN = re.compile(r"<([a-zA-Z][a-zA-Z0-9-]*)((?:\s+[^>]*)?)>", re.DOTALL)
    TAG_CLOSE = re.compile(r"</([a-zA-Z][a-zA-Z0-9-]*)\s*>")
    COMMENT = re.compile(r"<!--(.*?)-->", re.DOTALL)
    DOCTYPE = re.compile(r"<!DOCTYPE[^>]*>", re.IGNORECASE)
    SCRIPT = re.compile(r"<script[^>]*>(.*?)</script>", re.DOTALL | re.IGNORECASE)
    STYLE = re.compile(r"<style[^>]*>(.*?)</style>", re.DOTALL | re.IGNORECASE)
    ATTR_RE = re.compile(r'([a-zA-Z_][\w-]*)\s*(?:=\s*(?:"([^"]*)"|\'([^\']*)\'|(\S+)))?')

    def __init__(self):
        self.root = HTMLNode(tag="root")

    def parse(self, html: str) -> HTMLNode:
        """Parse HTML string into a DOM tree.

        Args:
            html: HTML string to parse.

        Returns:
            Root HTMLNode of the parsed tree.
        """
        self.root = HTMLNode(tag="root")
        if not html or not html.strip():
            return self.root

        # Pre-process: remove comments, scripts, styles
        html = self.COMMENT.sub("", html)
        html = self.SCRIPT.sub("", html)
        html = self.STYLE.sub("", html)
        html = self.DOCTYPE.sub("", html)

        current = self.root
        pos = 0
        text_buffer = ""

        while pos < len(html):
            # Find next tag
            tag_match = self.TAG_OPEN.search(html, pos)
            close_match = self.TAG_CLOSE.search(html, pos)

            # Determine which comes first
            next_tag_pos = tag_match.start() if tag_match else len(html)
            next_close_pos = close_match.start() if close_match else len(html)

            if next_tag_pos < next_close_pos and tag_match:
                # Text before tag
                text = html[pos:tag_match.start()]
                if text.strip():
                    text_node = HTMLNode(tag="text", parent=current)
                    text_node.text = unescape(text)
                    current.children.append(text_node)

                tag_name = tag_match.group(1).lower()
                attr_str = tag_match.group(2)
                attrs = self._parse_attrs(attr_str)

                node = HTMLNode(tag=tag_name, attrs=attrs, parent=current)
                current.children.append(node)

                if tag_name not in HTMLNode.VOID_ELEMENTS:
                    current = node

                pos = tag_match.end()

            elif close_match:
                # Text before closing tag
                text = html[pos:close_match.start()]
                if text.strip():
                    text_node = HTMLNode(tag="text", parent=current)
                    text_node.text = unescape(text)
                    current.children.append(text_node)

                close_tag = close_match.group(1).lower()
                # Walk up to find matching open tag
                temp = current
                while temp and temp.tag != close_tag and temp.parent:
                    temp = temp.parent
                if temp and temp.tag == close_tag:
                    current = temp.parent if temp.parent else self.root

                pos = close_match.end()
            else:
                # Remaining text
                text = html[pos:]
                if text.strip():
                    text_node = HTMLNode(tag="text", parent=current)
                    text_node.text = unescape(text)
                    current.children.append(text_node)
                break

        return self.root

    def _parse_attrs(self, attr_str: str) -> Dict[str, str]:
        """Parse HTML attribute string into dict."""
        attrs = {}
        for match in self.ATTR_RE.finditer(attr_str):
            name = match.group(1)
            value = match.group(2) or match.group(3) or match.group(4) or ""
            attrs[name] = unescape(value)
        return attrs

    def get_title(self, root: HTMLNode) -> str:
        """Extract page title."""
        title_node = root.find("title")
        return title_node.get_text_stripped() if title_node else ""

    def get_meta(self, root: HTMLNode) -> Dict[str, str]:
        """Extract meta tags."""
        metas = {}
        for meta in root.find_all("meta"):
            name = meta.get_attr("name") or meta.get_attr("property", "")
            content = meta.get_attr("content", "")
            if name and content:
                metas[name] = content
        return metas

    def get_links(self, root: HTMLNode, base_url: str = "") -> List[Dict[str, str]]:
        """Extract all links from the page."""
        links = []
        for a in root.find_all("a"):
            href = a.get_attr("href", "")
            text = a.get_text_stripped()
            if href and not href.startswith(("#", "javascript:", "mailto:")):
                link = {"href": href, "text": text}
                if base_url:
                    link["absolute_url"] = self._resolve_url(base_url, href)
                links.append(link)
        return links

    def get_images(self, root: HTMLNode, base_url: str = "") -> List[Dict[str, str]]:
        """Extract all images from the page."""
        images = []
        for img in root.find_all("img"):
            src = img.get_attr("src", "")
            alt = img.get_attr("alt", "")
            if src:
                image = {"src": src, "alt": alt}
                if base_url:
                    image["absolute_url"] = self._resolve_url(base_url, src)
                images.append(image)
        return images

    def _resolve_url(self, base: str, relative: str) -> str:
        """Resolve relative URL against base URL."""
        from urllib.parse import urljoin
        return urljoin(base, relative)

    def get_headings(self, root: HTMLNode) -> List[Dict[str, Any]]:
        """Extract all headings (h1-h6) with their level and text."""
        headings = []
        for level in range(1, 7):
            for h in root.find_all(f"h{level}"):
                headings.append({
                    "level": level,
                    "text": h.get_text_stripped(),
                    "id": h.get_attr("id", ""),
                })
        return headings

    def remove_tags(self, html: str) -> str:
        """Remove all HTML tags and return plain text."""
        return re.sub(r"<[^>]+>", "", html)
