"""Offline tests for the local JSON/Markdown journal store."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from journal.store import JournalStore
from journal.models import JournalEntry


class JournalStoreTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.store = JournalStore(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_create_and_get(self) -> None:
        entry = self.store.create("First entry", "Hello journal", tags=["hello"])
        self.assertIsNotNone(entry.id)
        fetched = self.store.get(entry.id)
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched.title, "First entry")
        self.assertEqual(fetched.content, "Hello journal")
        self.assertEqual(fetched.tags, ["hello"])
        self.assertEqual(fetched.created_at, fetched.updated_at)

    def test_update_preserves_created_at(self) -> None:
        entry = self.store.create("Title", "Body v1")
        first_created = entry.created_at
        entry.content = "Body v2"
        self.store.save(entry)
        fetched = self.store.get(entry.id)
        self.assertEqual(fetched.created_at, first_created)
        self.assertNotEqual(fetched.updated_at, entry.created_at)

    def test_list_sorted_by_updated_desc(self) -> None:
        first = self.store.create("Older", "a")
        second = self.store.create("Newer", "b")
        ordered = [e.id for e in self.store.list()]
        self.assertEqual(ordered, [second.id, first.id])

    def test_delete(self) -> None:
        entry = self.store.create("To delete", "x")
        self.assertTrue(self.store.delete(entry.id))
        self.assertIsNone(self.store.get(entry.id))
        self.assertFalse(self.store.delete(entry.id))

    def test_list_skips_corrupt_files(self) -> None:
        self.store.create("Good", "y")
        bad = Path(self.store.dir) / "corrupt.json"
        bad.write_text("{not valid json", encoding="utf-8")
        entries = self.store.list()
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].title, "Good")

    def test_to_markdown_includes_summary(self) -> None:
        entry = self.store.create("T", "C", tags=["a"])
        entry.summary = "A short summary."
        self.store.save(entry)
        md = self.store.to_markdown(entry)
        self.assertIn("# T", md)
        self.assertIn("## AI Summary", md)
        self.assertIn("A short summary.", md)
        self.assertIn("**Tags:** a", md)

    def test_export_all_writes_files(self) -> None:
        self.store.create("One", "c1")
        self.store.create("Two", "c2")
        out_dir = Path(self.tmp.name) / "export"
        written = self.store.export_all(out_dir)
        self.assertEqual(len(written), 2)
        for path in written:
            self.assertTrue(path.exists())
            self.assertTrue(path.read_text(encoding="utf-8").startswith("# "))


if __name__ == "__main__":
    unittest.main()
