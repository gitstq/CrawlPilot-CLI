"""
CSV Exporter - Export data to CSV format.
"""

import csv
import os
from typing import Any, List, Dict
from .base import BaseExporter


class CSVExporter(BaseExporter):
    """Export data to CSV files."""

    def export(self, data: Any, filename: str, **kwargs) -> str:
        """Export data to CSV file.

        Args:
            data: Data to export. Can be a list of dicts or list of lists.
            filename: Output filename.

        Returns:
            Path to the exported file.
        """
        filepath = self._get_filepath(filename, ".csv")

        if isinstance(data, list) and data and isinstance(data[0], dict):
            self._export_dicts(data, filepath, **kwargs)
        elif isinstance(data, list) and data and isinstance(data[0], list):
            self._export_lists(data, filepath, **kwargs)
        elif isinstance(data, dict):
            self._export_single_dict(data, filepath, **kwargs)
        else:
            raise ValueError(f"Unsupported data type for CSV export: {type(data)}")

        return filepath

    def _export_dicts(self, data: List[Dict], filepath: str, **kwargs):
        """Export list of dicts to CSV."""
        fieldnames = list(data[0].keys())
        # Collect all keys from all rows
        for row in data[1:]:
            for key in row.keys():
                if key not in fieldnames:
                    fieldnames.append(key)

        with open(filepath, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in data:
                # Flatten nested dicts
                flat_row = {}
                for k, v in row.items():
                    if isinstance(v, (list, dict)):
                        flat_row[k] = str(v)
                    else:
                        flat_row[k] = v
                writer.writerow(flat_row)

    def _export_lists(self, data: List[List], filepath: str, **kwargs):
        """Export list of lists to CSV."""
        with open(filepath, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            for row in data:
                writer.writerow(row)

    def _export_single_dict(self, data: Dict, filepath: str, **kwargs):
        """Export a single dict as key-value CSV."""
        with open(filepath, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Key", "Value"])
            for k, v in data.items():
                writer.writerow([k, str(v)])
