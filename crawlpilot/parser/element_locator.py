"""
Element Locator - Smart element locating with similarity matching.
Automatically generates CSS selectors and finds elements by content similarity.
"""

import re
import difflib
from typing import Optional, List, Dict, Any, Tuple

from .html_parser import HTMLNode


class ElementLocator:
    """Smart element locator with similarity-based matching."""

    def __init__(self, root: HTMLNode):
        """Initialize locator with a DOM tree root.

        Args:
            root: Root HTMLNode of the parsed DOM.
        """
        self.root = root

    def find_by_text(self, text: str, fuzzy: bool = False,
                     threshold: float = 0.6) -> List[HTMLNode]:
        """Find elements containing specific text.

        Args:
            text: Text to search for.
            fuzzy: Enable fuzzy matching.
            threshold: Minimum similarity ratio for fuzzy matching.

        Returns:
            List of matching HTMLNode objects.
        """
        results = []
        for node in self._iter_elements(self.root):
            node_text = node.get_text_stripped()
            if not node_text:
                continue
            if fuzzy:
                ratio = difflib.SequenceMatcher(None, text.lower(), node_text.lower()).ratio()
                if ratio >= threshold:
                    results.append((node, ratio))
            else:
                if text in node_text:
                    results.append((node, 1.0))

        results.sort(key=lambda x: x[1], reverse=True)
        return [r[0] for r in results]

    def find_by_regex(self, pattern: str) -> List[HTMLNode]:
        """Find elements whose text matches a regex pattern.

        Args:
            pattern: Regular expression pattern.

        Returns:
            List of matching HTMLNode objects.
        """
        results = []
        regex = re.compile(pattern, re.IGNORECASE)
        for node in self._iter_elements(self.root):
            node_text = node.get_text_stripped()
            if regex.search(node_text):
                results.append(node)
        return results

    def find_by_structure(self, tag: str, child_tags: Optional[List[str]] = None,
                          min_children: int = 0) -> List[HTMLNode]:
        """Find elements by their structural characteristics.

        Args:
            tag: Tag name of the container.
            child_tags: Expected child tag names.
            min_children: Minimum number of children.

        Returns:
            List of matching HTMLNode objects.
        """
        results = []
        for node in self.root.find_all(tag):
            element_children = [c for c in node.children if c.tag not in ("text", "root")]
            if len(element_children) >= min_children:
                if child_tags:
                    actual_tags = {c.tag for c in element_children}
                    if actual_tags.issuperset(set(child_tags)):
                        results.append(node)
                else:
                    results.append(node)
        return results

    def find_similar(self, reference: HTMLNode, scope: Optional[HTMLNode] = None,
                     min_similarity: float = 0.5) -> List[Tuple[HTMLNode, float]]:
        """Find elements structurally similar to a reference element.

        Args:
            reference: Reference HTMLNode to compare against.
            scope: Search scope (defaults to root).
            min_similarity: Minimum similarity score.

        Returns:
            List of (node, similarity_score) tuples.
        """
        scope = scope or self.root
        ref_signature = self._get_structure_signature(reference)
        results = []

        for node in self._iter_elements(scope):
            if node is reference:
                continue
            if node.tag != reference.tag:
                continue
            sig = self._get_structure_signature(node)
            ratio = difflib.SequenceMatcher(None, ref_signature, sig).ratio()
            if ratio >= min_similarity:
                results.append((node, ratio))

        results.sort(key=lambda x: x[1], reverse=True)
        return results

    def find_list_container(self) -> Optional[HTMLNode]:
        """Auto-detect the main list/container element on a page."""
        candidates = []

        for tag in ("ul", "ol", "table", "div"):
            for node in self.root.find_all(tag):
                children = [c for c in node.children if c.tag not in ("text", "root")]
                if len(children) >= 3:
                    score = self._score_list_container(node, children)
                    candidates.append((node, score))

        if candidates:
            candidates.sort(key=lambda x: x[1], reverse=True)
            return candidates[0][0]
        return None

    def find_article_body(self) -> Optional[HTMLNode]:
        """Auto-detect the main article/content area."""
        candidates = []

        for node in self.root.find_all("div"):
            text = node.get_text_stripped()
            if len(text) < 200:
                continue

            score = 0
            # Check for article-like attributes
            attrs_str = " ".join(node.attrs.values()).lower()
            if any(kw in attrs_str for kw in ("article", "content", "post", "entry", "story")):
                score += 30
            if node.has_attr("role") and "article" in node.get_attr("role"):
                score += 20
            if node.tag == "article":
                score += 25

            # Check for paragraph density
            paragraphs = node.find_all("p")
            score += min(len(paragraphs) * 5, 30)

            # Penalize for too many links (navigation)
            links = node.find_all("a")
            if len(links) > len(paragraphs) * 2:
                score -= 20

            # Text length bonus
            score += min(len(text) / 100, 15)

            candidates.append((node, score))

        if candidates:
            candidates.sort(key=lambda x: x[1], reverse=True)
            return candidates[0][0]
        return None

    def _score_list_container(self, node: HTMLNode, children: list) -> float:
        """Score a potential list container."""
        score = 0
        # Uniformity of children
        if len(children) >= 3:
            tags = [c.tag for c in children if c.tag not in ("text",)]
            if tags and len(set(tags)) == 1:
                score += 20
            elif tags:
                score += 10

        # Check for repeated structure
        if children:
            sigs = [self._get_structure_signature(c) for c in children[:5]]
            if len(sigs) >= 2:
                avg_sim = sum(
                    difflib.SequenceMatcher(None, sigs[0], s).ratio() for s in sigs[1:]
                ) / max(len(sigs) - 1, 1)
                score += avg_sim * 30

        # Check for list-specific attributes
        attrs_str = " ".join(node.attrs.values()).lower()
        if any(kw in attrs_str for kw in ("list", "items", "results", "products", "posts")):
            score += 15

        return score

    def _get_structure_signature(self, node: HTMLNode) -> str:
        """Generate a structural signature for similarity comparison."""
        parts = [node.tag]
        for child in node.children:
            if child.tag not in ("text", "root"):
                parts.append(child.tag)
        return "|".join(parts)

    def _iter_elements(self, root: HTMLNode) -> List[HTMLNode]:
        """Iterate all non-text elements."""
        result = []
        for child in root.children:
            if child.tag not in ("text", "root"):
                result.append(child)
                result.extend(self._iter_elements(child))
        return result
