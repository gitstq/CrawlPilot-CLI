"""
CSS Selector Generator - Automatically generates CSS selectors for HTML elements.
"""

import re
from typing import Optional, List, Dict
from .html_parser import HTMLNode


class CSSSelectorGenerator:
    """Generates unique CSS selectors for HTML elements."""

    def __init__(self, root: HTMLNode):
        """Initialize generator with DOM root.

        Args:
            root: Root HTMLNode of the parsed DOM.
        """
        self.root = root

    def generate(self, node: HTMLNode, strategy: str = "optimal") -> str:
        """Generate a CSS selector for the given element.

        Args:
            node: Target HTMLNode.
            strategy: Generation strategy ('optimal', 'id', 'class', 'path', 'attr').

        Returns:
            CSS selector string.
        """
        if strategy == "id":
            return self._by_id(node)
        elif strategy == "class":
            return self._by_class(node)
        elif strategy == "path":
            return self._by_path(node)
        elif strategy == "attr":
            return self._by_attr(node)
        else:
            return self._optimal(node)

    def _optimal(self, node: HTMLNode) -> str:
        """Generate the most concise unique selector."""
        # Try ID first
        if node.id:
            selector = f"#{node.id}"
            if self._is_unique(selector):
                return selector

        # Try class + tag
        if node.classes:
            cls = ".".join(node.classes)
            selector = f"{node.tag}.{cls}"
            if self._is_unique(selector):
                return selector

        # Try nth-child path
        path = self._build_path(node)
        if self._is_unique(path):
            return path

        # Fallback to full path
        return self._by_path(node)

    def _by_id(self, node: HTMLNode) -> str:
        """Generate selector using element ID."""
        if node.id:
            return f"#{node.id}"
        return self._optimal(node)

    def _by_class(self, node: HTMLNode) -> str:
        """Generate selector using element classes."""
        if node.classes:
            cls = ".".join(node.classes)
            return f"{node.tag}.{cls}"
        return self._by_path(node)

    def _by_path(self, node: HTMLNode) -> str:
        """Generate selector using full DOM path with nth-child."""
        parts = []
        current = node
        while current and current.tag not in ("root",):
            if current.tag == "text":
                current = current.parent
                continue
            nth = self._get_nth_child(current)
            if nth:
                parts.append(f"{current.tag}:nth-child({nth})")
            else:
                parts.append(current.tag)
            current = current.parent
        parts.reverse()
        return " > ".join(parts)

    def _by_attr(self, node: HTMLNode) -> str:
        """Generate selector using data attributes or other unique attrs."""
        for attr in ("data-id", "data-testid", "data-cy", "name", "role"):
            val = node.get_attr(attr)
            if val:
                selector = f"{node.tag}[{attr}=\"{val}\"]"
                if self._is_unique(selector):
                    return selector
        return self._optimal(node)

    def _build_path(self, node: HTMLNode, max_depth: int = 5) -> str:
        """Build a concise path selector."""
        parts = []
        current = node
        depth = 0
        while current and current.tag not in ("root",) and depth < max_depth:
            if current.tag == "text":
                current = current.parent
                continue
            nth = self._get_nth_child(current)
            if nth:
                parts.append(f"{current.tag}:nth-child({nth})")
            else:
                parts.append(current.tag)
            current = current.parent
            depth += 1

        parts.reverse()
        selector = " > ".join(parts)
        return selector

    def _get_nth_child(self, node: HTMLNode) -> int:
        """Get the nth-child index of a node among its siblings."""
        if not node.parent:
            return 0
        element_siblings = [
            c for c in node.parent.children
            if c.tag not in ("text", "root") and c.tag == node.tag
        ]
        if len(element_siblings) <= 1:
            return 0
        for i, sibling in enumerate(element_siblings):
            if sibling is node:
                return i + 1
        return 0

    def _is_unique(self, selector: str) -> bool:
        """Check if a selector matches exactly one element."""
        matches = self.root.select(selector)
        return len(matches) == 1

    def generate_batch(self, nodes: List[HTMLNode]) -> Dict[str, str]:
        """Generate selectors for multiple elements.

        Args:
            nodes: List of HTMLNode objects.

        Returns:
            Dict mapping element text (truncated) to selector.
        """
        result = {}
        for node in nodes:
            text = node.get_text_stripped()[:50]
            selector = self.generate(node)
            result[text] = selector
        return result
