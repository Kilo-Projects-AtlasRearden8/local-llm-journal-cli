"""Configuration for the journal CLI.

Configuration lives in a local JSON file (default:
~/.local-llm-journal/config.json). All values have sane defaults so the tool
works out of the box with a local Ollama instance.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

DEFAULT_CONFIG_PATH = Path.home() / ".local-llm-journal" / "config.json"

DEFAULTS = {
    "base_url": "http://localhost:11434/v1",
    "model": "llama3.2",
    "journal_dir": str(Path.home() / ".local-llm-journal" / "entries"),
    "temperature": 0.7,
    "max_tokens": 512,
}


def load_config(path: str | os.PathLike[str] | None = None) -> dict:
    """Load configuration, merging user values over defaults."""
    config_path = Path(path) if path else DEFAULT_CONFIG_PATH
    config = dict(DEFAULTS)
    if config_path.exists():
        try:
            with config_path.open("r", encoding="utf-8") as handle:
                user = json.load(handle)
            if isinstance(user, dict):
                config.update(user)
        except (json.JSONDecodeError, OSError):
            pass
    return config


def save_config(config: dict, path: str | os.PathLike[str] | None = None) -> None:
    """Persist configuration to the local config file."""
    config_path = Path(path) if path else DEFAULT_CONFIG_PATH
    config_path.parent.mkdir(parents=True, exist_ok=True)
    with config_path.open("w", encoding="utf-8") as handle:
        json.dump(config, handle, indent=2)
        handle.write("\n")
