"""
Embedding generation for XRPLBuilder using OpenRouter API.
BGE-M3 1024-dim embeddings.
"""

import logging
import os
import time
from typing import Optional

import httpx
from dotenv import load_dotenv
from tenacity import (
    before_sleep_log, retry, retry_if_exception_type,
    stop_after_attempt, wait_exponential,
)

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
DEFAULT_EMBEDDING_MODEL = os.getenv("DEFAULT_EMBEDDING", "baai/bge-m3")

logger = logging.getLogger(__name__)


class EmbeddingAPIError(Exception):
    def __init__(self, message: str, status_code: Optional[int] = None, response_body: Optional[str] = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body


class EmbeddingClient:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None, base_url: str = "https://openrouter.ai/api/v1"):
        self.api_key = api_key or OPENROUTER_API_KEY
        self.model = model or DEFAULT_EMBEDDING_MODEL
        self.base_url = base_url
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY is required")
        self.client = httpx.Client(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/xrplbuilder",
                "X-Title": "XRPLBuilder",
            },
            timeout=60.0,
        )

    def _parse_response(self, data: dict, expected: int = 1) -> list[list[float]]:
        if "error" in data:
            raise EmbeddingAPIError(f"API error: {data['error']}")
        if "data" not in data or not data["data"]:
            raise EmbeddingAPIError("Invalid response: missing 'data'")
        sorted_data = sorted(data["data"], key=lambda x: x.get("index", 0))
        return [item["embedding"] for item in sorted_data]

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((httpx.HTTPStatusError, httpx.TimeoutException, EmbeddingAPIError)),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True,
    )
    def embed(self, text: str) -> list[float]:
        response = self.client.post("/embeddings", json={"model": self.model, "input": text})
        if response.status_code != 200:
            if response.status_code == 429 or response.status_code >= 500:
                raise httpx.HTTPStatusError(f"HTTP {response.status_code}", request=response.request, response=response)
            raise EmbeddingAPIError("API error", status_code=response.status_code)
        return self._parse_response(response.json())[0]

    def embed_batch(self, texts: list[str], batch_size: int = 50) -> list[list[float]]:
        all_embeddings = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            for attempt in range(5):
                try:
                    response = self.client.post("/embeddings", json={"model": self.model, "input": batch})
                    if response.status_code != 200:
                        if (response.status_code == 429 or response.status_code >= 500) and attempt < 4:
                            time.sleep(2 * (2 ** attempt))
                            continue
                        raise EmbeddingAPIError("Batch API error", status_code=response.status_code)
                    all_embeddings.extend(self._parse_response(response.json(), len(batch)))
                    break
                except (httpx.TimeoutException, EmbeddingAPIError):
                    if attempt < 4:
                        time.sleep(2 * (2 ** attempt))
                        continue
                    raise
            if i + batch_size < len(texts):
                time.sleep(1.0)
        return all_embeddings

    def get_dimension(self) -> int:
        return len(self.embed("test"))

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
