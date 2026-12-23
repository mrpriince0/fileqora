import time
from collections import defaultdict, deque

from starlette.responses import JSONResponse


class BodyLimitMiddleware:
    """Stops oversized uploads while they stream in, before they are fully written to disk."""

    def __init__(self, app, max_bytes: int):
        self.app, self.max_bytes = app, max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST":
            return await self.app(scope, receive, send)
        too_big = JSONResponse({"detail": "Upload is larger than the allowed size."}, status_code=413)
        length = dict(scope["headers"]).get(b"content-length")
        if length and length.isdigit() and int(length) > self.max_bytes:
            return await too_big(scope, receive, send)
        total = 0

        async def limited():
            nonlocal total
            message = await receive()
            total += len(message.get("body", b""))
            if total > self.max_bytes:
                return {"type": "http.disconnect"}
            return message

        await self.app(scope, limited, send)


class RateLimiter:
    def __init__(self, per_minute: int):
        self.per_minute = per_minute
        self.hits: dict[str, deque] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        queue = self.hits[key]
        while queue and now - queue[0] > 60:
            queue.popleft()
        if len(queue) >= self.per_minute:
            return False
        queue.append(now)
        return True

    def prune(self) -> None:
        now = time.monotonic()
        for key in [k for k, q in self.hits.items() if not q or now - q[-1] > 60]:
            del self.hits[key]
