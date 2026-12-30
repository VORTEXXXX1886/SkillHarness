"""OpenAI-compatible model client for local and cloud models."""

import json
import os
import urllib.request
import urllib.error
from typing import List, Dict, Any, Optional


class ModelClient:
    """
    Minimal OpenAI-compatible chat client.
    Works with:
    - OpenAI / Azure / other cloud providers (set api_key + base_url)
    - Local models: Ollama, LM Studio, vLLM, llama.cpp server, etc.
      (usually base_url=http://localhost:11434/v1 or similar, api_key often optional)
    """

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        api_key: Optional[str] = None,
        base_url: str = "https://api.openai.com/v1",
        timeout: int = 60,
    ):
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY") or os.getenv("API_KEY") or "sk-local"
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.2) -> str:
        """Send a chat completion request and return the assistant content."""
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                return body["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            err = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Model API error {e.code}: {err}") from e
        except Exception as e:
            raise RuntimeError(f"Failed to call model: {e}") from e
