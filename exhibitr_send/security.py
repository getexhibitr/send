"""Local safety for an app that can spend money.

Send is a web app on 127.0.0.1. Any web page open in the same browser could
try to send requests to it, so every request must pass three checks:

1. Host header is exactly our 127.0.0.1:<port> (blocks DNS rebinding).
2. The per-launch session cookie matches this launch's token. The window opens
   /start?t=<token> once, which sets the cookie and redirects to /.
3. Anything that changes state (POST, PUT, PATCH, DELETE) must also come from
   our own page and carry the token in a form field or X-Send-Token header.
   "Our own page" means Origin is ours, or, for window engines that leave
   Origin out, the Referer starts with our address. "Origin: null" is refused.

A refused request logs which check failed (never the token) to help support.
"""

import hmac
import logging
import secrets

from flask import Flask, abort, redirect, request, url_for

COOKIE = "send_session"
TOKEN_FIELD = "send_token"
TOKEN_HEADER = "X-Send-Token"
UNSAFE = {"POST", "PUT", "PATCH", "DELETE"}

log = logging.getLogger("exhibitr_send.security")


def new_token() -> str:
    return secrets.token_urlsafe(32)


def _same(a: str | None, b: str) -> bool:
    return a is not None and hmac.compare_digest(a.encode(), b.encode())


def _refuse(reason: str):
    log.warning("Refused %s %s: %s", request.method, request.path, reason)
    abort(403)


def install(app: Flask, token: str, port: int) -> None:
    host = f"127.0.0.1:{port}"
    origin = f"http://{host}"

    def _from_our_page() -> bool:
        sent_origin = request.headers.get("Origin")
        if sent_origin is not None:
            return sent_origin == origin
        referer = request.headers.get("Referer", "")
        return referer.startswith(origin + "/")

    @app.before_request
    def _check():
        if request.host != host:
            _refuse("wrong Host header")

        if request.endpoint in ("start", "static"):
            return None

        if not _same(request.cookies.get(COOKIE), token):
            _refuse("missing or wrong session cookie")

        if request.method in UNSAFE:
            if not _from_our_page():
                _refuse(f"not from our page (Origin={request.headers.get('Origin')!r}, "
                        f"Referer set={bool(request.headers.get('Referer'))})")
            sent = request.headers.get(TOKEN_HEADER) or request.form.get(TOKEN_FIELD)
            if not _same(sent, token):
                _refuse("missing or wrong form token")
        return None

    @app.get("/start")
    def start():
        if not _same(request.args.get("t"), token):
            abort(403)
        resp = redirect(url_for("home"))
        resp.set_cookie(COOKIE, token, httponly=True, samesite="Strict", path="/")
        return resp

    @app.after_request
    def _headers(resp):
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["X-Content-Type-Options"] = "nosniff"
        # "no-referrer" makes Chromium (WebView2) send "Origin: null" on form posts,
        # which the Origin check rightly refuses. Same-origin keeps the real Origin.
        resp.headers["Referrer-Policy"] = "same-origin"
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.context_processor
    def _token():
        return {"send_token": token, "token_field": TOKEN_FIELD}
