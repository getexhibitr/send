from flask import request

from exhibitr_send.security import COOKIE, TOKEN_FIELD, TOKEN_HEADER

from .conftest import ORIGIN, TOKEN


def _add_post_route(app):
    @app.post("/_echo")
    def _echo():
        return "ok"


def test_start_with_right_token_sets_cookie_and_redirects(client):
    resp = client.get(f"/start?t={TOKEN}")
    assert resp.status_code == 302
    cookie = resp.headers["Set-Cookie"]
    assert COOKIE in cookie and "HttpOnly" in cookie and "SameSite=Strict" in cookie
    assert client.get("/").status_code == 200


def test_start_with_wrong_token_is_refused(client):
    assert client.get("/start?t=nope").status_code == 403
    assert client.get("/start").status_code == 403


def test_pages_need_the_cookie(client):
    assert client.get("/").status_code == 403


def test_wrong_cookie_is_refused(client):
    client.set_cookie(COOKIE, "nope", domain="127.0.0.1")
    assert client.get("/").status_code == 403


def test_wrong_host_is_refused_even_with_cookie(signed_in):
    assert signed_in.get("/", headers={"Host": "evil.example:5123"}).status_code == 403
    assert signed_in.get("/", headers={"Host": "localhost:5123"}).status_code == 403
    assert signed_in.get("/", headers={"Host": "127.0.0.1:9999"}).status_code == 403


def test_post_needs_origin_and_token(app, signed_in):
    _add_post_route(app)
    # Missing everything
    assert signed_in.post("/_echo").status_code == 403
    # Token but foreign origin
    assert signed_in.post("/_echo", data={TOKEN_FIELD: TOKEN},
                          headers={"Origin": "http://127.0.0.1:8000"}).status_code == 403
    # Origin but no token
    assert signed_in.post("/_echo", headers={"Origin": ORIGIN}).status_code == 403
    # Origin and wrong token
    assert signed_in.post("/_echo", data={TOKEN_FIELD: "nope"},
                          headers={"Origin": ORIGIN}).status_code == 403


def test_post_with_origin_and_token_passes(app, signed_in):
    _add_post_route(app)
    assert signed_in.post("/_echo", data={TOKEN_FIELD: TOKEN},
                          headers={"Origin": ORIGIN}).status_code == 200
    assert signed_in.post("/_echo",
                          headers={"Origin": ORIGIN, TOKEN_HEADER: TOKEN}).status_code == 200


def test_post_without_cookie_is_refused_even_with_token(app, client):
    _add_post_route(app)
    assert client.post("/_echo", data={TOKEN_FIELD: TOKEN},
                       headers={"Origin": ORIGIN}).status_code == 403


def test_security_headers(signed_in):
    resp = signed_in.get("/")
    assert resp.headers["X-Frame-Options"] == "DENY"
    assert resp.headers["Cache-Control"] == "no-store"


def test_token_never_in_page(signed_in):
    # The home page has no form yet; the token must not leak into plain pages.
    assert TOKEN not in signed_in.get("/").get_data(as_text=True)


def test_referrer_policy_keeps_origin_on_form_posts(signed_in):
    # "no-referrer" makes Chromium send "Origin: null", which broke Save on Windows.
    assert signed_in.get("/").headers["Referrer-Policy"] == "same-origin"


def test_null_origin_is_refused(app, signed_in):
    _add_post_route(app)
    assert signed_in.post("/_echo", data={TOKEN_FIELD: TOKEN},
                          headers={"Origin": "null"}).status_code == 403


def test_no_origin_but_our_referer_passes(app, signed_in):
    # Some window engines leave Origin out of same-page form posts.
    _add_post_route(app)
    assert signed_in.post("/_echo", data={TOKEN_FIELD: TOKEN},
                          headers={"Referer": ORIGIN + "/setup"}).status_code == 200


def test_no_origin_and_foreign_or_missing_referer_is_refused(app, signed_in):
    _add_post_route(app)
    assert signed_in.post("/_echo", data={TOKEN_FIELD: TOKEN},
                          headers={"Referer": "http://evil.example/"}).status_code == 403
    assert signed_in.post("/_echo", data={TOKEN_FIELD: TOKEN},
                          headers={"Referer": ORIGIN + ".evil.example/"}).status_code == 403
    assert signed_in.post("/_echo", data={TOKEN_FIELD: TOKEN}).status_code == 403


def test_refusal_logs_reason_without_token(app, signed_in, caplog):
    _add_post_route(app)
    signed_in.post("/_echo", data={TOKEN_FIELD: TOKEN}, headers={"Origin": "null"})
    assert "not from our page" in caplog.text
    assert TOKEN not in caplog.text
