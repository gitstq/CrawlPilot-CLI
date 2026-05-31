"""
Table Extractor - Extract structured data from HTML tables.
"""

import re
from typing import Optional, List, Dict, Any
from ..parser.html_parser import HTMLNode


class TableExtractor:
    """Extract structured data from HTML tables."""

    def __init__(self, root: HTMLNode):
        """Initialize table extractor.

        Args:
            root: Root HTMLNode of parsed DOM.
        """
        self.root = root

    def extract_all_tables(self) -> List[Dict[str, Any]]:
        """Extract all tables from the page.

        Returns:
            List of table dicts with headers, rows, and metadata.
        """
        tables = []
        for i, table in enumerate(self.root.find_all("table")):
            table_data = self._extract_table(table)
            if table_data and table_data["rows"]:
                table_data["index"] = i
                tables.append(table_data)
        return tables

    def extract_table_by_index(self, index: int) -> Optional[Dict[str, Any]]:
        """Extract a specific table by its index on the page.

        Args:
            index: Table index (0-based).

        Returns:
            Table data dict or None.
        """
        tables = self.root.find_all("table")
        if 0 <= index < len(tables):
            return self._extract_table(tables[index])
        return None

    def find_largest_table(self) -> Optional[Dict[str, Any]]:
        """Find the largest table on the page by row count."""
        tables = self.extract_all_tables()
        if tables:
            return max(tables, key=lambda t: len(t["rows"]))
        return None

    def _extract_table(self, table: HTMLNode) -> Dict[str, Any]:
        """Extract data from a single table element."""
        headers = []
        rows = []

        # Extract caption
        caption_node = table.find("caption")
        caption = caption_node.get_text_stripped() if caption_node else ""

        # Extract headers from thead or first tr
        thead = table.find("thead")
        if thead:
            header_row = thead.find("tr")
            if header_row:
                headers = self._extract_row_cells(header_row)

        # Extract rows from tbody or direct tr children
        tbody = table.find("tbody")
        tr_elements = tbody.find_all("tr") if tbody else table.find_all("tr")

        for tr in tr_elements:
            row = self._extract_row_cells(tr)
            if row:
                # If no explicit headers, use first row as headers
                if not headers and not rows:
                    headers = row
                else:
                    rows.append(row)

        return {
            "caption": caption,
            "headers": headers,
            "rows": rows,
            "row_count": len(rows),
            "col_count": len(headers) if headers else (len(rows[0]) if rows else 0),
        }

    def _extract_row_cells(self, tr: HTMLNode) -> List[str]:
        """Extract cell text from a table row."""
        cells = []
        for cell in tr.children:
            if cell.tag in ("th", "td"):
                text = cell.get_text_stripped()
                cells.append(text)
        return cells

    def to_dicts(self, table_data: Dict[str, Any]) -> List[Dict[str, str]]:
        """Convert table data to list of dicts using headers as keys.

        Args:
            table_data: Table data from extract_all_tables.

        Returns:
            List of dicts mapping header to cell value.
        """
        headers = table_data.get("headers", [])
        rows = table_data.get("rows", [])
        result = []
        for row in rows:
            row_dict = {}
            for i, val in enumerate(row):
                key = headers[i] if i < len(headers) else f"col_{i}"
                row_dict[key] = val
            result.append(row_dict)
        return result
