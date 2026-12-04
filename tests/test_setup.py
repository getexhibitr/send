import json

import keyring
from keyring.backends import fail

from exhibitr_send import keystore
from exhibitr_send.security import COOKIE, TOKEN_FIELD

from .conftest import FAKE_LIVE_KEY, FAKE_TEST_KEY, ORIGIN, SAMPLE_FROM, TOKEN, make_app


def _client(app):
    c = app.test_client()
    c.set_cookie(COOKIE, TOKEN, domain="127.0.0.1")
    return c


def _post(c, **fields):
    data = {TOKEN_FIELD: TOKEN, "units": "lb_oz", "label_format": "4x6", **SAMPLE_FROM, **fields}
    return c.post("/setup", data=data, headers={"Origin": ORIGIN})


def test_first_run_goes_to_setup(fresh_app):
    resp = _client(fresh_app).get("/")
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/setup")


def test_setup_saves_key_in_keychain_not_in_file(fresh_app, tmp_path, memory_keyring):
    c = _client(fresh_app)
    resp = _post(c, api_key=FAKE_TEST_KEY)
    assert resp.status_code == 302
    assert keystore.get_key() == FAKE_TEST_KEY
    saved = (tmp_path / "settings.json").read_text()
    assert FAKE_TEST_KEY not in saved
    assert json.loads(saved)["ship_from"]["zip"] == "62701"
    assert c.get("/").status_code == 200


def test_key_never_echoed_back(fresh_app):
    c = _client(fresh_app)
    _post(c, api_key=FAKE_TEST_KEY)
    page = c.get("/setup").get_data(as_text=True)
    assert FAKE_TEST_KEY not in page
    assert "Leave the box empty to keep it" in page


def test_bad_key_is_rejected(fresh_app):
    c = _client(fresh_app)
    resp = _post(c, api_key="sk_live_not_easypost")
    assert resp.status_code == 400
    assert keystore.get_key() is None
    assert "sk_live_not_easypost" not in resp.get_data(as_text=True)


def test_missing_address_is_rejected(fresh_app):
    c = _client(fresh_app)
    resp = _post(c, api_key=FAKE_TEST_KEY, zip="")
    assert resp.status_code == 400
    assert keystore.get_key() is None


def test_blank_key_keeps_existing_key(app, tmp_path):
    c = _client(app)
    assert _post(c, api_key="", city="Shelbyville").status_code == 302
    assert keystore.get_key() == FAKE_TEST_KEY


def test_test_mode_banner_on_every_page(app):
    c = _client(app)
    for path in ("/", "/setup"):
        assert "TEST MODE: no real labels." in c.get(path).get_data(as_text=True)


def test_live_key_has_no_test_banner(app):
    keystore.set_key(FAKE_LIVE_KEY)
    page = _client(app).get("/").get_data(as_text=True)
    assert "TEST MODE" not in page
    assert "LIVE" in page


def test_key_mode():
    assert keystore.key_mode(FAKE_TEST_KEY) == "test"
    assert keystore.key_mode(FAKE_LIVE_KEY) == "live"
    assert keystore.key_mode("abc") is None
    assert keystore.key_mode(None) is None


def test_no_keychain_refuses_and_explains(tmp_path):
    keyring.set_keyring(fail.Keyring())
    app = make_app(tmp_path)
    c = _client(app)
    for path in ("/", "/setup"):
        resp = c.get(path)
        assert resp.status_code == 503
        assert "can't start on this computer" in resp.get_data(as_text=True)
    # And it can't be used to save anything
    assert _post(c, api_key=FAKE_TEST_KEY).status_code == 503
