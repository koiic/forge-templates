"""Serves the built web app from the same address as the API, so no CORS setup is needed."""

from pathlib import Path

from fastapi import FastAPI
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

# Only our own files may run, so injected scripts are blocked by the browser.
CONTENT_SECURITY_POLICY = "; ".join(
    [
        "default-src 'self'",
        "img-src 'self' data:",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    ]
)


class WebHeadersMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["path"].startswith("/api/"):
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["content-security-policy"] = CONTENT_SECURITY_POLICY
                headers["x-content-type-options"] = "nosniff"
                headers["referrer-policy"] = "same-origin"
                # Built files have a hash in their name, so a new version gets a new address.
                built = scope["path"].startswith("/assets/") and message["status"] == 200
                headers["cache-control"] = (
                    "public, max-age=31536000, immutable" if built else "no-cache"
                )
            await send(message)

        await self.app(scope, receive, send_with_headers)


def serve_web(app: FastAPI, directory: Path) -> None:
    # Unknown pages get index.html, so that links into the app work.
    app.frontend("/", directory=directory, fallback="index.html", check_dir=True)
    app.add_middleware(WebHeadersMiddleware)
