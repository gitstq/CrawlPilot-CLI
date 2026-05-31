"""
Base Exporter - Abstract base class for data exporters.
"""

import json
import os
from typing import Any, List, Dict


class BaseExporter:
    """Base exporter class."""

    def __init__(self, output_dir: str = "."):
        """Initialize exporter.

        Args:
            output_dir: Directory to save exported files.
        """
        self.output_dir = output_dir

    def export(self, data: Any, filename: str, **kwargs) -> str:
        """Export data to a file.

        Args:
            data: Data to export.
            filename: Output filename.
            **kwargs: Additional export options.

        Returns:
            Path to the exported file.
        """
        raise NotImplementedError

    def _ensure_dir(self):
        """Ensure output directory exists."""
        os.makedirs(self.output_dir, exist_ok=True)

    def _get_filepath(self, filename: str, extension: str) -> str:
        """Get full file path."""
        self._ensure_dir()
        if not filename.endswith(extension):
            filename = f"{filename}.{extension}"
        return os.path.join(self.output_dir, filename)
