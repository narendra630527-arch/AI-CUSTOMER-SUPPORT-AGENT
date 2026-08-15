"""
Anthropic Claude Messages API Integration for NovaCart Support Assistant (Phase 3).
Features async/sync execution, exponential backoff retries, and graceful template fallback.
"""
import os
import time
import asyncio
from typing import Optional, Callable
import httpx

# Feature flag & Configuration
USE_LLM_RESPONSES = os.getenv("USE_LLM_RESPONSES", "false").lower() in ("true", "1", "yes")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-7-sonnet-20250219")

def call_anthropic_api(prompt: str, max_retries: int = 3) -> str:
    """
    Synchronous call to Anthropic Messages API with exponential backoff for rate limits and transient errors.
    """
    if not ANTHROPIC_API_KEY:
        raise ValueError("ANTHROPIC_API_KEY is not configured.")

    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }

    payload = {
        "model": ANTHROPIC_MODEL,
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }

    delay = 1.0

    with httpx.Client(timeout=30.0) as client:
        for attempt in range(max_retries):
            try:
                response = client.post(url, headers=headers, json=payload)
                if response.status_code == 200:
                    data = response.json()
                    content_blocks = data.get("content", [])
                    text_parts = [b.get("text", "") for b in content_blocks if b.get("type") == "text"]
                    return "".join(text_parts).strip()
                elif response.status_code in (429, 500, 502, 503, 504) and attempt < max_retries - 1:
                    time.sleep(delay)
                    delay *= 2
                else:
                    response.raise_for_status()
            except (httpx.RequestError, httpx.HTTPStatusError) as e:
                if attempt < max_retries - 1:
                    time.sleep(delay)
                    delay *= 2
                else:
                    raise RuntimeError(f"Anthropic API call failed after {max_retries} attempts: {str(e)}")

    raise RuntimeError("Failed to generate response from Anthropic API.")

async def call_anthropic_api_async(prompt: str, max_retries: int = 3) -> str:
    """
    Asynchronous call to Anthropic Messages API using httpx.AsyncClient.
    Does not block the FastAPI event loop.
    """
    if not ANTHROPIC_API_KEY:
        raise ValueError("ANTHROPIC_API_KEY is not configured.")

    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }

    payload = {
        "model": ANTHROPIC_MODEL,
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }

    delay = 1.0

    async with httpx.AsyncClient(timeout=30.0) as client:
        for attempt in range(max_retries):
            try:
                response = await client.post(url, headers=headers, json=payload)
                if response.status_code == 200:
                    data = response.json()
                    content_blocks = data.get("content", [])
                    text_parts = [b.get("text", "") for b in content_blocks if b.get("type") == "text"]
                    return "".join(text_parts).strip()
                elif response.status_code in (429, 500, 502, 503, 504) and attempt < max_retries - 1:
                    await asyncio.sleep(delay)
                    delay *= 2
                else:
                    response.raise_for_status()
            except (httpx.RequestError, httpx.HTTPStatusError) as e:
                if attempt < max_retries - 1:
                    await asyncio.sleep(delay)
                    delay *= 2
                else:
                    raise RuntimeError(f"Anthropic API async call failed: {str(e)}")

    raise RuntimeError("Failed to generate response from Anthropic API.")

def get_configured_llm_callable() -> Optional[Callable[[str], str]]:
    """Returns the synchronous LLM callable if feature flag is active, else None."""
    if USE_LLM_RESPONSES and ANTHROPIC_API_KEY:
        return call_anthropic_api
    return None

def is_llm_enabled() -> bool:
    """Check if LLM responses are enabled and API key is set."""
    return bool(USE_LLM_RESPONSES and ANTHROPIC_API_KEY)
