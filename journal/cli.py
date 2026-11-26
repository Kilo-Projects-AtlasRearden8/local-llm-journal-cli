"""Command-line interface for the local LLM journal."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Iterable, Sequence

from .config import load_config, save_config
from .llm import LLMClient
from .models import JournalEntry
from .store import JournalStore


def _store_from_config(config: dict) -> JournalStore:
    return JournalStore(config["journal_dir"])


def _client_from_config(config: dict) -> LLMClient:
    return LLMClient(
        base_url=config["base_url"],
        model=config["model"],
        temperature=float(config.get("temperature", 0.7)),
        max_tokens=int(config.get("max_tokens", 512)),
    )


def cmd_add(args: argparse.Namespace, config: dict) -> int:
    store = _store_from_config(config)
    content = args.content
    if content is None:
        if args.file:
            content = Path(args.file).read_text(encoding="utf-8")
        elif args.stdin:
            content = sys.stdin.read()
        else:
            content = sys.stdin.read()
    entry = store.create(title=args.title or "Untitled", content=content, tags=args.tags)
    print(f"Saved entry {entry.id}")
    return 0


def cmd_list(args: argparse.Namespace, config: dict) -> int:
    store = _store_from_config(config)
    entries = store.list()
    if not entries:
        print("No entries yet. Create one with: llm-journal add")
        return 0
    for entry in entries:
        tag_str = f" [{', '.join(entry.tags)}]" if entry.tags else ""
        summary_marker = " *" if entry.summary else ""
        print(f"{entry.id}  {entry.title}{tag_str}{summary_marker}")
    return 0


def cmd_show(args: argparse.Namespace, config: dict) -> int:
    store = _store_from_config(config)
    entry = store.get(args.id)
    if entry is None:
        print(f"Entry {args.id} not found", file=sys.stderr)
        return 1
    print(store.to_markdown(entry), end="")
    return 0


def cmd_summarize(args: argparse.Namespace, config: dict) -> int:
    store = _store_from_config(config)
    entry = store.get(args.id)
    if entry is None:
        print(f"Entry {args.id} not found", file=sys.stderr)
        return 1
    client = _client_from_config(config)
    summary = client.summarize(entry.content)
    entry.summary = summary
    store.save(entry)
    print(summary)
    return 0


def cmd_export(args: argparse.Namespace, config: dict) -> int:
    store = _store_from_config(config)
    entry = store.get(args.id)
    if entry is None:
        print(f"Entry {args.id} not found", file=sys.stderr)
        return 1
    markdown = store.to_markdown(entry)
    if args.output:
        Path(args.output).write_text(markdown, encoding="utf-8")
        print(f"Exported to {args.output}")
    else:
        print(markdown, end="")
    return 0


def cmd_config_show(args: argparse.Namespace, config: dict) -> int:
    for key, value in config.items():
        print(f"{key} = {value}")
    return 0


def cmd_config_set(args: argparse.Namespace, config: dict) -> int:
    key = args.key
    value = args.value
    if key in ("temperature", "max_tokens"):
        try:
            value = float(value) if key == "temperature" else int(value)
        except ValueError:
            print(f"Invalid value for {key}: {value}", file=sys.stderr)
            return 1
    config[key] = value
    save_config(config)
    print(f"Set {key} = {value}")
    return 0


from pathlib import Path  # noqa: E402  (kept near CLI usage)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="llm-journal",
        description="Private local journal with optional AI summaries (Ollama by default).",
    )
    parser.add_argument(
        "--dir",
        dest="journal_dir",
        help="Journal storage directory (overrides config).",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Create a new journal entry")
    p_add.add_argument("--title", default="Untitled")
    p_add.add_argument("--content", help="Entry content (default: read from stdin)")
    p_add.add_argument("--file", help="Read content from this file")
    p_add.add_argument(
        "--tags", nargs="*", default=[], help="Space-separated tags"
    )
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List journal entries")
    p_list.set_defaults(func=cmd_list)

    p_show = sub.add_parser("show", help="Show an entry")
    p_show.add_argument("id")
    p_show.set_defaults(func=cmd_show)

    p_sum = sub.add_parser("summarize", help="Generate an AI summary for an entry")
    p_sum.add_argument("id")
    p_sum.set_defaults(func=cmd_summarize)

    p_export = sub.add_parser("export", help="Export an entry to Markdown")
    p_export.add_argument("id")
    p_export.add_argument("--output", help="Write Markdown to this file")
    p_export.set_defaults(func=cmd_export)

    p_cfg = sub.add_parser("config", help="View or set configuration")
    cfg_sub = p_cfg.add_subparsers(dest="config_action", required=True)
    p_cfg_show = cfg_sub.add_parser("show")
    p_cfg_show.set_defaults(func=cmd_config_show)
    p_cfg_set = cfg_sub.add_parser("set")
    p_cfg_set.add_argument("key")
    p_cfg_set.add_argument("value")
    p_cfg_set.set_defaults(func=cmd_config_set)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    config = load_config()
    if getattr(args, "journal_dir", None):
        config["journal_dir"] = args.journal_dir
    return args.func(args, config)


if __name__ == "__main__":
    raise SystemExit(main())
