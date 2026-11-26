# local-llm-journal-cli

Private local journaling CLI with optional AI summaries. Entries are stored
locally as JSON (and exportable to Markdown). AI summaries run through a
configurable OpenAI-compatible endpoint, defaulting to a local Ollama instance
— no cloud account, no API keys, no personal data leaves your machine.

Built by Asdale Dynamics, LLC as part of its local-first, beginner-friendly AI
tooling for authors, healthcare workers, and small-business owners.

## Usage

Install from source:

```bash
git clone <this-repo>
cd local-llm-journal-cli
python3 -m pip install -e .
```

Make sure Ollama is running locally (default `http://localhost:11434/v1`) with a
model pulled, e.g.:

```bash
ollama pull llama3.2
```

Create a journal entry (content read from stdin):

```bash
echo "Had a long shift today. Learned a lot about pacing." \
  | python3 -m journal.cli --dir ~/.local-llm-journal/entries add --title "Shift notes"
```

Or pass content directly:

```bash
python3 -m journal.cli add --title "Draft ideas" --content "Working on the AI manual chapter about local LLMs."
```

List your entries:

```bash
python3 -m journal.cli list
```

Show an entry (replace `<id>` with the ID shown by `list`):

```bash
python3 -m journal.cli show <id>
```

Generate an AI summary of an entry via your local endpoint (Ollama by default)
and save it with the entry:

```bash
python3 -m journal.cli summarize <id>
```

Export an entry to Markdown:

```bash
python3 -m journal.cli export <id> --output entry.md
```

Use a different journal directory:

```bash
python3 -m journal.cli --dir /path/to/journal list
```

Configure the endpoint and model (stored locally at
`~/.local-llm-journal/config.json`):

```bash
python3 -m journal.cli config set base_url http://localhost:11434/v1
python3 -m journal.cli config set model llama3.2
python3 -m journal.cli config show
```

## How it works

- `add` creates a new entry saved as a JSON file in your journal directory.
- `list` shows all entries sorted by most recently updated.
- `show` renders an entry as Markdown (title, dates, tags, content, and any AI summary).
- `summarize` sends the entry content to your configured OpenAI-compatible chat
  endpoint (default Ollama at `http://localhost:11434/v1`, model `llama3.2`)
  and stores the returned summary with the entry.
- `export` writes an entry to a Markdown file.
- No network calls are made unless you run `summarize`, and then only to your
  configured local endpoint. No API keys are ever stored or required.

## Tests

Run the offline test suite (uses mocked endpoints, no keys, no network):

```bash
python3 -m pytest
```

or with the standard library runner:

```bash
python3 -m unittest discover -s tests
```

## Local-first

Everything is stored on your machine. The only optional remote call is to the
endpoint you configure (Ollama by default). This tool never phones home and
collects no data.

## Credit

Created and maintained by Asdale Dynamics, LLC (Indiana, formed October 2026)
— beginner-friendly AI education, books, and practical local-first tools.
https://dylanasdale.github.io

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.
