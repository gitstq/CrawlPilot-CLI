"""
List Extractor - Extract repeated list items from web pages.
"""

import re
from typing import Optional, List, Dict, Any
from ..parser.html_parser import HTMLNode
from ..parser.element_locator import ElementLocator


class ListExtractor:
    """Extract structured list data from web pages."""

    def __init__(self, root: HTMLNode, base_url: str = ""):
        """Initialize list extractor.

        Args:
            root: Root HTMLNode of parsed DOM.
            base_url: Base URL for resolving relative links.
        """
        self.root = root
        self.base_url = base_url
        self.locator = ElementLocator(root)

    def extract_list_items(self, container_selector: Optional[str] = None) -> List[Dict[str, Any]]:
        """Extract list items from the page.

        Args:
            container_selector: CSS selector for the list container.
                If None, auto-detects the main list.

        Returns:
            List of item dicts with text, link, image, and other fields.
        """
        if container_selector:
            container = self.root.select(container_selector)
            if container:
                items = self._extract_from_container(container[0])
                return items

        # Auto-detect list container
        container = self.locator.find_list_container()
        if container:
            return self._extract_from_container(container)

        # Fallback: try ul/ol elements
        for tag in ("ul", "ol"):
            lists = self.root.find_all(tag)
            if lists:
                return self._extract_from_list(lists[0])

        return []

    def extract_all_lists(self) -> List[Dict[str, Any]]:
        """Extract all lists on the page.

        Returns:
            List of list data dicts with container info and items.
        """
        result = []
        for tag in ("ul", "ol"):
            for lst in self.root.find_all(tag):
                items = self._extract_from_list(lst)
                if len(items) >= 2:
                    result.append({
                        "tag": tag,
                        "item_count": len(items),
                        "items": items,
                    })
        return result

    def _extract_from_container(self, container: HTMLNode) -> List[Dict[str, Any]]:
        """Extract items from a generic container."""
        items = []
        children = [c for c in container.children if c.tag not in ("text", "root")]

        if not children:
            return items

        # Detect item tag (most common child tag)
        tag_counts = {}
        for child in children:
            if child.tag not in ("text", "root"):
                tag_counts[child.tag] = tag_counts.get(child.tag, 0) + 1

        item_tag = max(tag_counts, key=tag_counts.get) if tag_counts else None

        for child in children:
            if item_tag and child.tag != item_tag:
                continue
            item = self._extract_item(child)
            if item:
                items.append(item)

        return items

    def _extract_from_list(self, list_node: HTMLNode) -> List[Dict[str, Any]]:
        """Extract items from a ul/ol element."""
        items = []
        for li in list_node.find_all("li"):
            item = self._extract_item(li)
            if item:
                items.append(item)
        return items

    def _extract_item(self, node: HTMLNode) -> Optional[Dict[str, Any]]:
        """Extract structured data from a list item."""
        text = node.get_text_stripped()
        if not text:
            return None

        item = {"text": text}

        # Extract link
        link = node.find("a")
        if link:
            href = link.get_attr("href", "")
            if href:
                if self.base_url and not href.startswith(("http", "#", "javascript:")):
                    from urllib.parse import urljoin
                    href = urljoin(self.base_url, href)
                item["link"] = href
                item["link_text"] = link.get_text_stripped()

        # Extract image
        img = node.find("img")
        if img:
            src = img.get_attr("src", "")
            if src:
                if self.base_url and not src.startswith(("http", "data:")):
                    from urllib.parse import urljoin
                    src = urljoin(self.base_url, src)
                item["image"] = src
                item["image_alt"] = img.get_attr("alt", "")

        # Extract description (text after main heading/link)
        desc_node = node.find("p")
        if desc_node:
            item["description"] = desc_node.get_text_stripped()

        # Extract metadata (time, span with class)
        for meta_class in ["date", "time", "meta", "info", "price", "rating"]:
            meta_node = node.find(class_name=meta_class)
            if meta_node:
                item[meta_class] = meta_node.get_text_stripped()

        return item
