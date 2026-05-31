"""
Text Utilities - Text processing and cleaning helpers.
"""

import re
import html
from typing import Optional, List


class TextUtils:
    """Text processing utility functions."""

    @staticmethod
    def clean(text: str) -> str:
        """Clean text by removing extra whitespace and normalizing."""
        if not text:
            return ""
        text = html.unescape(text)
        text = re.sub(r"[\r\n\t]+", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    @staticmethod
    def truncate(text: str, max_length: int = 100,
                 suffix: str = "...") -> str:
        """Truncate text to max length."""
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix

    @staticmethod
    def extract_sentences(text: str, max_count: int = 5) -> List[str]:
        """Extract sentences from text."""
        sentences = re.split(r'[.!?。！？]+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 10][:max_count]

    @staticmethod
    def word_count(text: str) -> int:
        """Count words in text (handles both CJK and Latin)."""
        # Count CJK characters
        cjk = len(re.findall(r'[\u4e00-\u9fff\u3040-\u309f\u30a0-\u30ff]', text))
        # Count Latin words
        latin = len(re.findall(r'[a-zA-Z]+', text))
        return cjk + latin

    @staticmethod
    def char_count(text: str) -> int:
        """Count characters excluding whitespace."""
        return len(re.sub(r'\s', '', text))

    @staticmethod
    def reading_time(text: str, cpm: int = 300) -> int:
        """Estimate reading time in minutes.

        Args:
            text: Text content.
            cpm: Characters per minute (default 300 for mixed content).
        """
        chars = TextUtils.char_count(text)
        return max(1, int(chars / cpm))

    @staticmethod
    def remove_html_tags(text: str) -> str:
        """Remove all HTML tags from text."""
        return re.sub(r'<[^>]+>', '', text)

    @staticmethod
    def extract_urls(text: str) -> List[str]:
        """Extract URLs from text."""
        pattern = r'https?://[^\s<>"\'()\[\]{}]+'
        return list(set(re.findall(pattern, text)))

    @staticmethod
    def slugify(text: str, max_length: int = 50) -> str:
        """Convert text to URL-friendly slug."""
        text = text.lower().strip()
        text = re.sub(r'[^\w\s-]', '', text)
        text = re.sub(r'[\s_]+', '-', text)
        text = re.sub(r'-+', '-', text)
        return text[:max_length].strip('-')

    @staticmethod
    def similarity(text1: str, text2: str) -> float:
        """Calculate simple text similarity ratio."""
        import difflib
        return difflib.SequenceMatcher(None, text1.lower(), text2.lower()).ratio()

    @staticmethod
    def is_chinese(text: str) -> bool:
        """Check if text is primarily Chinese."""
        cjk_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        total_chars = len(text.replace(' ', ''))
        return total_chars > 0 and cjk_chars / total_chars > 0.5
