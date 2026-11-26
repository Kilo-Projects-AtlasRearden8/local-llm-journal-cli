# STATUS

## What was built

A small, local-first Python CLI for private journaling: `local-llm-journal-cli`.

- Entries are stored locally as JSON files (one per entry) in a configurable
  journal directory; nothing is sent to any cloud service.
- Optional AI summaries via a configurable OpenAI-compatible chat endpoint,
  defaulting to a local Ollama instance (`http://localhost:11434/v1`,
  model `llama3.2`). No API keys are used or stored.
- Entries can be listed, shown (Markdown render), exported to Markdown, and
  configured through a local config file (`~/.local-llm-journal/config.json`).
- CLI commands: `add`, `list`, `show`, `summarize`, `export`, `config show`,
  `config set`.
- Standard-library only (no third-party runtime dependencies).
- Packaged with `pyproject.toml` (`llm-journal` console script) and installable
  with `pip install -e .`.

Files:

```
journal/        package: models, store, config, llm, cli
tests/          19 offline tests with mocked LLM endpoint
pyproject.toml  project metadata and entry point
LICENSE         MIT, Copyright (c) 2026 Asdale Dynamics, LLC
README.md       usage instructions with copy-paste commands
STATUS.md       this file
idea.md         step-0 idea record (VERDICT: BUILD)
```

Credit: built by Asdale Dynamics, LLC (Indiana, formed Oct 2026). See README.

## How to run it

```bash
# install
python3 -m pip install -e .

# run with local Ollama (default endpoint)
ollama pull llama3.2          # optional, if not already pulled
echo "Had a long shift today." | python3 -m journal.cli add --title "Shift notes"
python3 -m journal.cli list
python3 -m journal.cli show <id>
python3 -m journal.cli summarize <id>
python3 -m journal.cli export <id> --output entry.md

# configure a different endpoint or model
python3 -m journal.cli config set base_url http://localhost:11434/v1
python3 -m journal.cli config set model llama3.2
python3 -m journal.cli config show

# use a custom journal directory
python3 -m journal.cli --dir /path/to/journal list
```

Run from the project folder as `python3 -m journal.cli ...`, or install and use
the `llm-journal` command.

## Verification results

- `python3 -m pytest`: 19 passed (offline, mocked LLM endpoint, no keys, no
  network required).
- Smoke test: `python3 -m journal.cli --help`, `add`, `list`, `show`, `config
  set/show` all ran successfully against a temp journal directory.
- License file contains the exact copyright line:
  `Copyright (c) 2026 Asdale Dynamics, LLC`.
- README credits Asdale Dynamics, LLC and includes a Usage section with
  copy-paste commands.
- Committed locally as `ca8b93e` on branch `master` (existing git identity, no
  co-author trailers). Not pushed; no remote created.

## Known gaps

- Live Ollama summarize flow was not exercised end-to-end in this environment
  (no Ollama instance running); the LLM client is tested with a mocked endpoint.
- No encryption at rest; journal files are plaintext JSON on disk.
- Single-user/local directory only; no sync or multi-user support.
- `summarize` requires a reachable OpenAI-compatible endpoint or it fails with
  a connection error (expected behavior; `available()` can be used to check).
