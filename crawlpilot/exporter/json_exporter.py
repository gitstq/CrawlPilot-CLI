"""
JSON Exporter - Export data to JSON format.
"""

import json
from typing import Any
from .base import BaseExporter


class JSONExporter(BaseExporter):
    """Export data to JSON files."""

    def export(self, data: Any, filename: str, indent: int = 2,
               ensure_ascii: bool = False, **kwargs) -> str:
        """Export data to JSON file.

        Args:
            data: Data to export (must be JSON serializable).
            filename: Output filename.
            indent: JSON indentation level.
            ensure_ascii: Whether to escape non-ASCII characters.

        Returns:
            Path to the exported file.
        """
        filepath = self._get_filepath(filename, ".json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=indent, ensure_ascii=ensure_ascii, default=str)
        return filepath
