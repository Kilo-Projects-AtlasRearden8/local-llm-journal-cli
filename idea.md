Problem: Dylan Asdale writes daily private journal entries as an AI author and needs them stored locally (privacy-first, no cloud), but he wants optional AI-generated summaries of entries run through his local Ollama instance instead of sending data to OpenAI cloud APIs. Existing journal apps either force cloud sync or don't integrate with local LLMs at all.
Who: Dylan Asdale (registered nurse turned AI author, founder of Asdale Dynamics, LLC) and similar privacy-conscious local-AI users running Ollama.
Today: He copies journal text into Ollama chat manually, which is tedious, loses context, and leaves no linked summary stored with the entry.
Alternatives: Obsidian + Local LLM plugin (requires Obsidian, electron-heavy, GUI-only); Day One journal (cloud sync, no local LLM integration, subscription).
Why this wins: A tiny Python CLI that stores entries as local JSON/Markdown, optionally summarizes via a configurable OpenAI-compatible endpoint defaulting to Ollama, with zero cloud dependencies and no API keys needed.
VERDICT: BUILD
