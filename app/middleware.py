"""
Structured Logging & Observability Middleware for FastAPI (Phase 7).
Tracks request IDs, status codes, latency, and endpoints.
"""
import time
import uuid
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("novacart.api")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = f"req-{uuid.uuid4().hex[:8]}"
        request.state.request_id = request_id
        start_time = time.perf_counter()

        response = await call_next(request)

        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time-MS"] = str(duration_ms)

        log_data = f"[REQ_ID: {request_id}] {request.method} {request.url.path} -> {response.status_code} ({duration_ms}ms)"
        if response.status_code >= 400:
            logger.warning(log_data)
        else:
            logger.info(log_data)

        return response
