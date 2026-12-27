"""Frontend service: serves the static site and forwards /api/ to the backend service.

The browser talks to one origin only, so the session cookie stays SameSite=Strict and no
CORS is needed. This process holds no data and no secrets.

Local run (from the frontend folder):
    ..\\.venv\\Scripts\\python -m uvicorn server:app --port 8000
"""
from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager
from http.cookiejar import CookieJar, DefaultCookiePolicy
from pathlib import Path

import httpx
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

log = logging.getLogger(__name__)

STATIC = Path(__file__).parent / "static"
DEFAULT_BACKEND = "http://127.0.0.1:8001"
MAX_BODY = 1_000_000  # bytes; the API only takes small JSON bodies
# Only these headers cross the proxy.
REQUEST_HEADERS = ("accept", "content-type", "cookie", "user-agent")
RESPONSE_HEADERS = ("content-type", "set-cookie", "cache-control")


def _error(message: str, status: int) -> JSONResponse:
    return JSONResponse({"error": message, "detail": message}, status_code=status,
                        headers={"Cache-Control": "no-store"})


async def index(request: Request) -> Response:
    return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})


async def health(request: Request) -> Response:
    return JSONResponse({"status": "ok"})


async def proxy(request: Request) -> Response:
    body = bytearray()
    async for chunk in request.stream():
        body += chunk
        if len(body) > MAX_BODY:
            return _error("הבקשה גדולה מדי.", 413)
    headers = {k: request.headers[k] for k in REQUEST_HEADERS if k in request.headers}
    # Tells the backend whether the browser used HTTPS, which decides the cookie's Secure flag.
    headers["x-forwarded-proto"] = request.url.scheme
    try:
        upstream = await request.app.state.client.request(
            request.method, request.url.path, params=request.url.query.encode("latin-1"),
            headers=headers, content=bytes(body))
    except httpx.HTTPError as e:
        log.error("backend unreachable: %s", type(e).__name__)
        return _error("השרת לא זמין כרגע. נסו שוב בעוד רגע.", 502)
    response = Response(upstream.content, status_code=upstream.status_code)
    for key, value in upstream.headers.multi_items():
        if key.lower() in RESPONSE_HEADERS:
            response.headers.append(key, value)
    return response


class _Static(StaticFiles):
    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        response.headers["Cache-Control"] = "no-cache"
        return response


def create_app(backend_url: str | None = None, transport: httpx.AsyncBaseTransport | None = None) -> Starlette:
    url = (backend_url or os.environ.get("BACKEND_URL") or DEFAULT_BACKEND).rstrip("/")

    @asynccontextmanager
    async def lifespan(app: Starlette):
        # trust_env=False: traffic to the backend must never go through a system HTTP proxy.
        # The client is shared by all visitors, so it must never remember cookies: otherwise one
        # visitor's session would be sent with everyone else's requests.
        no_cookies = CookieJar(policy=DefaultCookiePolicy(allowed_domains=[]))
        async with httpx.AsyncClient(base_url=url, transport=transport, timeout=30, trust_env=False,
                                     cookies=no_cookies) as client:
            app.state.client = client
            yield

    return Starlette(lifespan=lifespan, routes=[
        Route("/", index),
        Route("/health", health),
        Route("/api/{path:path}", proxy, methods=["GET", "POST"]),
        Mount("/static", _Static(directory=STATIC)),
    ])


app = create_app()
