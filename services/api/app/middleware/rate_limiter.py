"""Rate-limiting middleware (token bucket via Redis)."""

from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.redis import redis_client

RATE_LIMIT = 100        # requests
RATE_WINDOW = 60        # seconds


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        key = f"rate_limit:{client_ip}"

        current = await redis_client.incr(key)
        if current == 1:
            await redis_client.expire(key, RATE_WINDOW)

        if current > RATE_LIMIT:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")

        return await call_next(request)
