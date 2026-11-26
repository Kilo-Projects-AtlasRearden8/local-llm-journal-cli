"""Data models for journal entries."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


def now_iso() -> str:
    """Return current UTC time as an ISO-8601 string."""
    return datetime.now(timezone.utc).isoformat()


@dataclass
class JournalEntry:
    """A single journal entry stored locally as JSON."""

    id: str
    title: str
    content: str
    created_at: str
    updated_at: str
    summary: str = ""
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "summary": self.summary,
            "tags": list(self.tags),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "JournalEntry":
        return cls(
            id=data["id"],
            title=data["title"],
            content=data["content"],
            created_at=data["created_at"],
            updated_at=data["updated_at"],
            summary=data.get("summary", ""),
            tags=list(data.get("tags", [])),
        )

    def mark_updated(self) -> None:
        self.updated_at = now_iso()
