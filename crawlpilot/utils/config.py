"""
Config - Configuration management for CrawlPilot.
"""

import json
import os
from typing import Dict, Any, Optional


class Config:
    """Configuration manager for CrawlPilot."""

    DEFAULTS = {
        "max_urls": 100,
        "max_depth": 3,
        "same_domain": True,
        "timeout": 30,
        "max_retries": 3,
        "retry_delay": 2.0,
        "requests_per_second": 2.0,
        "min_delay": 0.5,
        "max_delay": 3.0,
        "anti_detect": True,
        "output_dir": "./crawl_output",
        "output_format": "json",
        "checkpoint": True,
        "theme": "dark",
        "log_level": "INFO",
        "log_file": None,
        "proxy": None,
        "user_agent": None,
        "extract_tables": True,
        "extract_articles": True,
        "extract_lists": True,
        "extract_links": True,
        "extract_images": True,
        "extract_emails": False,
        "extract_phones": False,
    }

    def __init__(self, config_dict: Optional[Dict[str, Any]] = None,
                 config_file: Optional[str] = None):
        """Initialize configuration.

        Args:
            config_dict: Configuration dictionary (overrides defaults).
            config_file: Path to JSON config file.
        """
        self._config = dict(self.DEFAULTS)

        if config_file and os.path.exists(config_file):
            with open(config_file, "r", encoding="utf-8") as f:
                file_config = json.load(f)
                self._config.update(file_config)

        if config_dict:
            self._config.update(config_dict)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        return self._config.get(key, default)

    def set(self, key: str, value: Any):
        """Set a configuration value."""
        self._config[key] = value

    def to_dict(self) -> Dict[str, Any]:
        """Export configuration as dictionary."""
        return dict(self._config)

    def save(self, filepath: str):
        """Save configuration to JSON file."""
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)

    @classmethod
    def from_file(cls, filepath: str) -> "Config":
        """Create Config from a JSON file."""
        return cls(config_file=filepath)

    def __getattr__(self, name: str) -> Any:
        if name in self._config:
            return self._config[name]
        raise AttributeError(f"Config has no attribute '{name}'")
