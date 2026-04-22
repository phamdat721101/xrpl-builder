"""Base class for MCP tools — Bedrock primary, OpenRouter fallback."""

import json
import logging
import os
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional

import httpx
from dotenv import load_dotenv

logger = logging.getLogger(__name__)
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-oss-120b")
FALLBACK_MODEL = os.getenv("FALLBACK_MODEL", "qwen/qwen3.5-flash-02-23")
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-sonnet-4-20250514")

# Try boto3 import
try:
    import boto3
    from botocore.exceptions import ClientError

    _HAS_BOTO3 = True
except ImportError:
    _HAS_BOTO3 = False


@dataclass
class ToolResult:
    """Standard result format for all tools."""

    success: bool
    data: dict = field(default_factory=dict)
    error: Optional[str] = None

    def to_dict(self) -> dict:
        if self.error:
            return {"error": self.error}
        return self.data


class BaseTool(ABC):
    """Base class for all MCP tools. Bedrock primary, OpenRouter fallback."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or OPENROUTER_API_KEY
        self.openrouter_model = model or OPENROUTER_MODEL
        self.bedrock_model = BEDROCK_MODEL_ID
        self.bedrock_client = None

        # Init Bedrock if possible
        if _HAS_BOTO3:
            region = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-east-1"))
            key_id = os.getenv("AWS_ACCESS_KEY_ID")
            secret = os.getenv("AWS_SECRET_ACCESS_KEY")
            if key_id and secret:
                try:
                    self.bedrock_client = boto3.client(
                        "bedrock-runtime",
                        region_name=region,
                        aws_access_key_id=key_id,
                        aws_secret_access_key=secret,
                    )
                except Exception as e:
                    logger.warning("[BaseTool] Bedrock init failed: %s", e)
            else:
                logger.warning("[BaseTool] AWS creds missing, Bedrock disabled")
        else:
            logger.warning("[BaseTool] boto3 not installed, Bedrock disabled")

        # Init OpenRouter — allow missing keys (template-only mode)
        if not self.api_key and not self.bedrock_client:
            logger.warning("[BaseTool] No LLM backend configured — template-only mode")

        self.client = httpx.Client(
            base_url="https://openrouter.ai/api/v1",
            headers={
                "Authorization": f"Bearer {self.api_key or ''}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/xrplbuilder",
                "X-Title": "XRPLBuilder",
            },
            timeout=120.0,
        )

    @abstractmethod
    def execute(self, **kwargs) -> dict:
        pass

    def _call_llm(
        self,
        messages: list[dict],
        temperature: float = 0.2,
        max_tokens: int = 4096,
        model: Optional[str] = None,
    ) -> str:
        """Bedrock primary (3 attempts) → OpenRouter fallback (3+2 attempts). Never throws."""
        current_max_tokens = max_tokens

        # Phase 1: Bedrock
        if self.bedrock_client:
            for attempt in range(3):
                try:
                    body = json.dumps({
                        "anthropic_version": "bedrock-2023-05-31",
                        "max_tokens": current_max_tokens,
                        "temperature": temperature,
                        "messages": messages,
                    })
                    resp = self.bedrock_client.invoke_model(
                        modelId=self.bedrock_model, body=body, contentType="application/json"
                    )
                    data = json.loads(resp["body"].read())
                    content = data.get("content", [{}])[0].get("text", "")
                    stop = data.get("stop_reason", "")

                    if stop == "max_tokens":
                        old = current_max_tokens
                        current_max_tokens = min(int(current_max_tokens * 1.5), 32000)
                        logger.warning("[Bedrock] Truncated attempt %d, %d→%d", attempt + 1, old, current_max_tokens)
                        if attempt == 2 and content.strip():
                            return content
                        continue

                    if content.strip():
                        return content

                    logger.warning("[Bedrock] Empty response attempt %d", attempt + 1)
                except Exception as e:
                    err_name = type(e).__name__
                    logger.warning("[Bedrock] %s attempt %d: %s", err_name, attempt + 1, e)
                    time.sleep(min(2**attempt, 4))

            logger.warning("[Bedrock] Exhausted, falling back to OpenRouter")

        # Phase 2: OpenRouter primary — 3 attempts
        if self.api_key:
            primary = model or self.openrouter_model
            for attempt in range(3):
                result = self._openrouter_call(primary, messages, temperature, current_max_tokens)
                if result is not None:
                    if result == "__truncated__":
                        old = current_max_tokens
                        current_max_tokens = min(int(current_max_tokens * 1.5), 32000)
                        logger.warning("[OpenRouter] Truncated %d→%d", old, current_max_tokens)
                        continue
                    return result
                time.sleep(min(2**attempt, 4))

            # Phase 3: OpenRouter fallback — 2 attempts
            logger.warning("[OpenRouter] Primary exhausted, trying fallback: %s", FALLBACK_MODEL)
            for attempt in range(2):
                result = self._openrouter_call(FALLBACK_MODEL, messages, temperature, current_max_tokens)
                if result and result != "__truncated__":
                    return result
                time.sleep(min(2**attempt, 4))

        logger.error("[_call_llm] All attempts failed")
        return ""

    def _openrouter_call(self, model, messages, temperature, max_tokens) -> Optional[str]:
        """Single OpenRouter call. Returns content, '__truncated__', or None."""
        try:
            resp = self.client.post(
                "/chat/completions",
                json={"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens},
            )
            if resp.status_code in (400, 401, 403):
                logger.error("[OpenRouter] %d: %s", resp.status_code, resp.text[:200])
                return None
            if resp.status_code == 429 or resp.status_code >= 500:
                return None
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            if data["choices"][0].get("finish_reason") == "length":
                return "__truncated__" if not content.strip() else content
            return content if content and content.strip() else None
        except Exception as e:
            logger.warning("[OpenRouter] Error: %s", e)
            return None

    def _validate_required(self, kwargs: dict, required: list[str]) -> Optional[str]:
        missing = [r for r in required if not kwargs.get(r)]
        return f"Missing required parameters: {', '.join(missing)}" if missing else None

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
