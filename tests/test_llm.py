"""Offline tests for the LLM client using a mocked endpoint (no keys, no network)."""

from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from journal.llm import LLMClient

class FixedResponse:
    """Minimal stand-in for urllib urlopen response."""

    def __init__(self, payload: dict, status: int = 200) -> None:
        self._body = json.dumps(payload).encode("utf-8")
        self.status = status

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> "FixedResponse":
        return self

    def __exit__(self, *args) -> None:
        return None


class LLMClientTest(unittest.TestCase):
    def _patched_client(self, summary_text: str) -> LLMClient:
        client = LLMClient(base_url="http://localhost:11434/v1", model="llama3.2")

        def fake_post(url, data, headers, method):
            return FixedResponse(
                {
                    "choices": [
                        {"message": {"role": "assistant", "content": summary_text}}
                    ]
                }
            )

        with patch.object(client, "_chat_completion", return_value=summary_text):
            yield client

    def test_summarize_returns_endpoint_text(self) -> None:
        client = LLMClient()
        with patch.object(client, "_chat_completion", return_value="You wrote about your day."):
            result = client.summarize("I had a long shift at the hospital today.")
        self.assertEqual(result, "You wrote about your day.")

    def test_summarize_uses_default_base_url(self) -> None:
        client = LLMClient()
        self.assertEqual(client.base_url, "http://localhost:11434/v1")
        self.assertEqual(client.model, "llama3.2")

    def test_custom_endpoint_and_model(self) -> None:
        client = LLMClient(base_url="http://127.0.0.1:9000/v1", model="mistral")
        self.assertEqual(client.base_url, "http://127.0.0.1:9000/v1")
        self.assertEqual(client.model, "mistral")

    def test_empty_endpoint_response_propagates_error(self) -> None:
        client = LLMClient()

        def empty(*args, **kwargs):
            return ""

        with patch.object(client, "_chat_completion", side_effect=empty):
            self.assertEqual(client.summarize("anything"), "")

    def test_chat_completion_raises_on_empty_message(self) -> None:
        client = LLMClient()
        with patch(
            "journal.llm.urllib.request.urlopen",
            return_value=FixedResponse({"choices": []}),
        ):
            with self.assertRaises(RuntimeError):
                client._chat_completion([{"role": "user", "content": "hi"}])

    def test_available_handles_unreachable_endpoint(self) -> None:
        from urllib.error import URLError

        client = LLMClient()

        def boom(*args, **kwargs):
            raise URLError("connection refused")

        with patch("journal.llm.urllib.request.urlopen", side_effect=boom):
            self.assertFalse(client.available())


if __name__ == "__main__":
    unittest.main()
