"""Client for optional AI summaries via an OpenAI-compatible endpoint.

Default endpoint is a local Ollama instance (http://localhost:11434/v1).
No API keys are ever required or stored. The endpoint and model are fully
configurable so any OpenAI-compatible server (Ollama, LM Studio, vLLM, etc.)
can be used.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Iterable

SUMMARY_SYSTEM_PROMPT = (
    "You are a helpful assistant that writes concise, warm summaries of "
    "private journal entries. Summarize the entry below in 2-4 sentences, "
    "preserving the tone and any meaningful details. Do not add advice, "
    "judgment, or medical interpretation."
)


class LLMClient:
    """Minimal OpenAI-compatible chat client using only the standard library."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434/v1",
        model: str = "llama3.2",
        temperature: float = 0.7,
        max_tokens: int = 512,
        timeout: float = 30.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout

    def _chat_completion(self, messages: list[dict]) -> str:
        """Send a chat completion request and return the assistant message."""
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url=f"{self.base_url}/chat/completions",
            data=data,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            body = response.read().decode("utf-8")
        result = json.loads(body)
        choices = result.get("choices") or []
        if not choices:
            raise RuntimeError("LLM endpoint returned no choices")
        message = choices[0].get("message") or {}
        content = message.get("content")
        if not content:
            raise RuntimeError("LLM endpoint returned an empty message")
        return content

    def summarize(self, content: str) -> str:
        """Ask the endpoint to summarize journal entry content."""
        messages = [
            {"role": "system", "content": SUMMARY_SYSTEM_PROMPT},
            {"role": "user", "content": content},
        ]
        return self._chat_completion(messages)

    def available(self) -> bool:
        """Return True if the endpoint responds (best-effort, offline-safe)."""
        try:
            request = urllib.request.Request(
                url=f"{self.base_url}/models", method="GET"
            )
            with urllib.request.urlopen(request, timeout=5.0) as response:
                return response.status == 200
        except Exception:
            return False
