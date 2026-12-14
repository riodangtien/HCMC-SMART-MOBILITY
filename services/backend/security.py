"""Local request boundaries. No user-supplied paths, commands or identity fields."""

import time
from collections import deque
from threading import Lock

from starlette.datastructures import Headers
from starlette.responses import JSONResponse


class LocalGuard:
    def __init__(self, app, settings):
        self.app = app
        self.settings = settings
        self.requests = deque()
        self.lock = Lock()

    async def __call__(self, scope, receive, send):
        if scope["type"] not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return
        headers = Headers(scope=scope)
        code = None
        if headers.get("origin") is not None and headers["origin"] not in self.settings.origins:
            code = "ORIGIN_DENIED"
        if headers.get("sec-fetch-site") == "cross-site":
            code = "CROSS_SITE_DENIED"
        if code:
            if scope["type"] == "websocket":
                await send({"type": "websocket.close", "code": 1008})
            else:
                await JSONResponse({"error": {"code": code}}, status_code=403)(scope, receive, send)
            return
        if scope["type"] == "http" and scope["path"].startswith("/v1/"):
            with self.lock:
                now = time.monotonic()
                while self.requests and self.requests[0] <= now - 60:
                    self.requests.popleft()
                exceeded = len(self.requests) >= self.settings.request_limit
                if not exceeded:
                    self.requests.append(now)
            if exceeded:
                await JSONResponse(
                    {"error": {"code": "LOCAL_RATE_LIMIT"}},
                    status_code=429,
                    headers={"Retry-After": "60"},
                )(scope, receive, send)
                return
        if scope["type"] == "http" and scope["method"] in ("POST", "PUT", "PATCH"):
            body = bytearray()
            while True:
                msg = await receive()
                if msg["type"] == "http.disconnect":
                    return
                body.extend(msg.get("body", b""))
                if len(body) > self.settings.max_body:
                    await JSONResponse({"error": {"code": "REQUEST_TOO_LARGE"}}, status_code=413)(
                        scope, receive, send
                    )
                    return
                if not msg.get("more_body"):
                    break
            original = receive

            async def bounded_receive():
                nonlocal body
                if body is not None:
                    result = bytes(body)
                    body = None
                    return {"type": "http.request", "body": result, "more_body": False}
                return await original()

            receive = bounded_receive

        async def secured_send(message):
            if message["type"] == "http.response.start":
                message.setdefault("headers", []).extend(
                    [
                        (b"x-content-type-options", b"nosniff"),
                        (b"cache-control", b"no-store"),
                        (b"x-frame-options", b"DENY"),
                        (b"referrer-policy", b"no-referrer"),
                    ]
                )
            await send(message)

        await self.app(scope, receive, secured_send)
