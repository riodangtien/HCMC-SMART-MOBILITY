"""Local request boundaries. No user-supplied paths, commands or identity fields."""

import time
from collections import deque
from threading import Lock

from starlette.datastructures import Headers
from starlette.responses import JSONResponse


def host_of(value):
    """Host part of a Host header: [::1]:8000, 10.0.0.5:8000 or name:8000."""
    if value.startswith("["):
        return value[1 : value.find("]")]
    return value.split(":")[0] if value.count(":") == 1 else value


class LocalGuard:
    def __init__(self, app, settings):
        self.app = app
        self.settings = settings
        self.clients = {}  # per client address on the campus network, one bucket locally
        self.lock = Lock()

    async def __call__(self, scope, receive, send):
        if scope["type"] not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return
        headers = Headers(scope=scope)
        code = None
        if self.settings.lan and not self.settings.host_allowed(host_of(headers.get("host", ""))):
            code = "HOST_DENIED"  # TrustedHostMiddleware does this when bound to loopback
        origin = headers.get("origin")
        if origin is not None and not self.settings.origin_allowed(origin):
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
            client = (scope.get("client") or ("local", 0))[0] if self.settings.lan else "local"
            with self.lock:
                now = time.monotonic()
                window = self.clients.setdefault(client, deque())
                while window and window[0] <= now - 60:
                    window.popleft()
                exceeded = len(window) >= self.settings.request_limit
                if not exceeded:
                    window.append(now)
                if len(self.clients) > 1024:  # forget idle clients
                    for key in [k for k, w in self.clients.items() if not w]:
                        del self.clients[key]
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
