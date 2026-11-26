"""Local JSON/Markdown storage for journal entries."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Iterable

from .models import JournalEntry, now_iso


class JournalStore:
    """Persists journal entries as individual JSON files in a local directory.

    Entries can also be rendered to Markdown. Nothing is ever sent over the
    network by this module; it is strictly local-first.
    """

    def __init__(self, journal_dir: str | os.PathLike[str]) -> None:
        self.dir = Path(journal_dir)
        self.dir.mkdir(parents=True, exist_ok=True)

    def _path(self, entry_id: str) -> Path:
        return self.dir / f"{entry_id}.json"

    def save(self, entry: JournalEntry, update_timestamp: bool = True) -> JournalEntry:
        """Write an entry to disk, creating or updating as needed."""
        if update_timestamp:
            entry.mark_updated()
        path = self._path(entry.id)
        with path.open("w", encoding="utf-8") as handle:
            json.dump(entry.to_dict(), handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        return entry

    def create(self, title: str, content: str, tags: Iterable[str] | None = None) -> JournalEntry:
        """Create and save a new entry with a fresh UUID."""
        import uuid

        entry_id = str(uuid.uuid4())
        now = now_iso()
        entry = JournalEntry(
            id=entry_id,
            title=title,
            content=content,
            created_at=now,
            updated_at=now,
            tags=list(tags or []),
        )
        return self.save(entry, update_timestamp=False)

    def get(self, entry_id: str) -> JournalEntry | None:
        path = self._path(entry_id)
        if not path.exists():
            return None
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        return JournalEntry.from_dict(data)

    def list(self) -> list[JournalEntry]:
        """Return all entries sorted by updated_at descending."""
        entries: list[JournalEntry] = []
        for path in sorted(self.dir.glob("*.json")):
            try:
                with path.open("r", encoding="utf-8") as handle:
                    entries.append(JournalEntry.from_dict(json.load(handle)))
            except (json.JSONDecodeError, OSError):
                continue
        entries.sort(key=lambda e: e.updated_at, reverse=True)
        return entries

    def delete(self, entry_id: str) -> bool:
        path = self._path(entry_id)
        if not path.exists():
            return False
        path.unlink()
        return True

    def to_markdown(self, entry: JournalEntry) -> str:
        """Render a single entry as Markdown."""
        lines = [
            f"# {entry.title}",
            "",
            f"**ID:** {entry.id}",
            f"**Created:** {entry.created_at}",
            f"**Updated:** {entry.updated_at}",
        ]
        if entry.tags:
            lines.append(f"**Tags:** {', '.join(entry.tags)}")
        lines += [
            "",
            "## Content",
            "",
            entry.content,
        ]
        if entry.summary:
            lines += [
                "",
                "## AI Summary",
                "",
                entry.summary,
            ]
        lines.append("")
        return "\n".join(lines)

    def export_all(self, output_dir: str | os.PathLike[str]) -> list[Path]:
        """Export every entry to individual Markdown files in output_dir."""
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        written: list[Path] = []
        for entry in self.list():
            target = out / f"{entry.id}.md"
            target.write_text(self.to_markdown(entry), encoding="utf-8")
            written.append(target)
        return written
