"""
Checkpoint Manager - Save and restore crawl state for resume capability.
"""

import json
import os
import time
from typing import Optional, Dict, Any


class CheckpointManager:
    """Manage crawl checkpoints for resume capability."""

    def __init__(self, checkpoint_dir: str = ".crawlpilot_checkpoints"):
        """Initialize checkpoint manager.

        Args:
            checkpoint_dir: Directory to store checkpoint files.
        """
        self.checkpoint_dir = checkpoint_dir
        os.makedirs(checkpoint_dir, exist_ok=True)

    def save(self, state: Dict[str, Any], name: str = "crawl") -> str:
        """Save crawl state to a checkpoint file.

        Args:
            state: Crawl state to save.
            name: Checkpoint name.

        Returns:
            Path to checkpoint file.
        """
        state["_checkpoint_time"] = time.time()
        state["_checkpoint_version"] = "1.0"

        filepath = os.path.join(self.checkpoint_dir, f"{name}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, default=str)
        return filepath

    def load(self, name: str = "crawl") -> Optional[Dict[str, Any]]:
        """Load crawl state from checkpoint file.

        Args:
            name: Checkpoint name.

        Returns:
            Saved state dict or None if not found.
        """
        filepath = os.path.join(self.checkpoint_dir, f"{name}.json")
        if not os.path.exists(filepath):
            return None

        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def exists(self, name: str = "crawl") -> bool:
        """Check if checkpoint exists."""
        filepath = os.path.join(self.checkpoint_dir, f"{name}.json")
        return os.path.exists(filepath)

    def list_checkpoints(self) -> list:
        """List all available checkpoints."""
        checkpoints = []
        for f in os.listdir(self.checkpoint_dir):
            if f.endswith(".json"):
                filepath = os.path.join(self.checkpoint_dir, f)
                stat = os.stat(filepath)
                checkpoints.append({
                    "name": f[:-5],
                    "file": filepath,
                    "size": stat.st_size,
                    "modified": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(stat.st_mtime)),
                })
        return checkpoints

    def delete(self, name: str = "crawl") -> bool:
        """Delete a checkpoint."""
        filepath = os.path.join(self.checkpoint_dir, f"{name}.json")
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        return False

    def cleanup(self, max_age_hours: int = 24):
        """Delete checkpoints older than max_age_hours."""
        now = time.time()
        for f in os.listdir(self.checkpoint_dir):
            if f.endswith(".json"):
                filepath = os.path.join(self.checkpoint_dir, f)
                age = now - os.stat(filepath).st_mtime
                if age > max_age_hours * 3600:
                    os.remove(filepath)
