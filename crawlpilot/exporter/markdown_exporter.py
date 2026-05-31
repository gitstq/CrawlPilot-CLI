"""
Markdown Exporter - Export data to Markdown format.
"""

from typing import Any, List, Dict
from .base import BaseExporter


class MarkdownExporter(BaseExporter):
    """Export data to Markdown files."""

    def export(self, data: Any, filename: str, title: str = "", **kwargs) -> str:
        """Export data to Markdown file.

        Args:
            data: Data to export.
            filename: Output filename.
            title: Optional document title.

        Returns:
            Path to the exported file.
        """
        filepath = self._get_filepath(filename, ".md")
        lines = []

        if title:
            lines.append(f"# {title}\n")

        if isinstance(data, dict):
            lines.extend(self._dict_to_md(data))
        elif isinstance(data, list) and data and isinstance(data[0], dict):
            lines.extend(self._list_of_dicts_to_md(data))
        elif isinstance(data, list):
            lines.extend(self._list_to_md(data))
        elif isinstance(data, str):
            lines.append(data)
        else:
            lines.append(str(data))

        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return filepath

    def _dict_to_md(self, data: Dict, indent: int = 0) -> List[str]:
        """Convert dict to Markdown lines."""
        lines = []
        prefix = "  " * indent
        for key, value in data.items():
            if isinstance(value, dict):
                lines.append(f"{prefix}**{key}:**")
                lines.extend(self._dict_to_md(value, indent + 1))
            elif isinstance(value, list):
                lines.append(f"{prefix}**{key}:**")
                for item in value:
                    if isinstance(item, dict):
                        lines.extend(self._dict_to_md(item, indent + 1))
                    else:
                        lines.append(f"{prefix}- {item}")
            else:
                lines.append(f"{prefix}- **{key}:** {value}")
        return lines

    def _list_of_dicts_to_md(self, data: List[Dict]) -> List[str]:
        """Convert list of dicts to Markdown table."""
        if not data:
            return ["*(No data)*"]

        headers = list(data[0].keys())
        for row in data[1:]:
            for key in row.keys():
                if key not in headers:
                    headers.append(key)

        lines = []
        # Header row
        header_line = "| " + " | ".join(str(h) for h in headers) + " |"
        separator = "| " + " | ".join("---" for _ in headers) + " |"
        lines.append(header_line)
        lines.append(separator)

        # Data rows
        for row in data:
            cells = []
            for h in headers:
                val = row.get(h, "")
                if isinstance(val, (list, dict)):
                    val = str(val)
                cells.append(str(val).replace("|", "\\|").replace("\n", " "))
            lines.append("| " + " | ".join(cells) + " |")

        return lines

    def _list_to_md(self, data: List) -> List[str]:
        """Convert list to Markdown bullet points."""
        lines = []
        for item in data:
            if isinstance(item, dict):
                lines.extend(self._dict_to_md(item))
            else:
                lines.append(f"- {item}")
        return lines
