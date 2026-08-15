"""
In-Memory Rate Limiter for Customer Query Endpoint (Phase 7).
Protects the LLM backend from abuse using a sliding-window algorithm.
"""
import os
import time
from typing import Dict, List
from fastapi import HTTPException, status

RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "20"))
WINDOW_SECONDS = 60.0

# Maps session_id -> list of unix timestamps
_REQUEST_HISTORY: Dict[str, List[float]] = {}

def check_rate_limit(session_id: str, max_requests: int = RATE_LIMIT_PER_MINUTE) -> None:
    """
    Check if a session_id has exceeded the request threshold within the sliding window.
    Raises HTTPException 429 if rate limit is exceeded.
    """
    now = time.time()
    cutoff = now - WINDOW_SECONDS

    # Clean old requests
    timestamps = _REQUEST_HISTORY.get(session_id, [])
    active_timestamps = [ts for ts in timestamps if ts > cutoff]

    if len(active_timestamps) >= max_requests:
        retry_after = int(WINDOW_SECONDS - (now - active_timestamps[0])) + 1
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded (Max {max_requests} requests/min). Please wait {retry_after}s before trying again.",
            headers={"Retry-After": str(retry_after)}
        )

    active_timestamps.append(now)
    _REQUEST_HISTORY[session_id] = active_timestamps

def reset_rate_limiter() -> None:
    """Reset rate limiter state (useful for tests)."""
    global _REQUEST_HISTORY
    _REQUEST_HISTORY = {}
