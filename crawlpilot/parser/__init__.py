"""
Parser module - HTML parsing and element locating engine.
"""

from .html_parser import HTMLParser
from .element_locator import ElementLocator
from .css_selector import CSSSelectorGenerator

__all__ = ["HTMLParser", "ElementLocator", "CSSSelectorGenerator"]
