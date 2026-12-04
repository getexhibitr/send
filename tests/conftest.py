import keyring
import pytest
from flask.testing import FlaskClient
from keyring.backend import KeyringBackend

from exhibitr_send import keystore, settings
from exhibitr_send.app import create_app
from exhibitr_send.security import COOKIE

TOKEN = "test-token-not-a-secret"
PORT = 5123
HOST = f"127.0.0.1:{PORT}"
ORIGIN = f"http://{HOST}"
FAKE_TEST_KEY = "EZTK" + "0" * 28
FAKE_LIVE_KEY = "EZAK" + "0" * 28
SAMPLE_FROM = {"name": "Sample Breeder", "street1": "1 Sample Rd", "city": "Springfield",
               "state": "IL", "zip": "62701"}


class MemoryKeyring(KeyringBackend):
    priority = 1

    def __init__(self):
        super().__init__()
        self.store = {}

    def get_password(self, service, username):
        return self.store.get((service, username))

    def set_password(self, service, username, password):
        self.store[(service, username)] = password

    def delete_password(self, service, username):
        self.store.pop((service, username), None)


class LocalClient(FlaskClient):
    """Test client that talks to http://127.0.0.1:<port> like the real window."""

    def open(self, *args, **kwargs):
        kwargs.setdefault("base_url", ORIGIN)
        return super().open(*args, **kwargs)


@pytest.fixture(autouse=True)
def memory_keyring():
    ring = MemoryKeyring()
    old = keyring.get_keyring()
    keyring.set_keyring(ring)
    yield ring
    keyring.set_keyring(old)


def make_app(folder):
    app = create_app(TOKEN, PORT, folder=folder)
    app.test_client_class = LocalClient
    return app


@pytest.fixture
def fresh_app(tmp_path):
    """First run: no key, no settings."""
    return make_app(tmp_path)


@pytest.fixture
def app(tmp_path):
    """Set up already, with a test key and a ship-from address."""
    keystore.set_key(FAKE_TEST_KEY)
    settings.save(tmp_path, settings.Settings(ship_from=SAMPLE_FROM))
    return make_app(tmp_path)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def signed_in(client):
    client.set_cookie(COOKIE, TOKEN, domain="127.0.0.1")
    return client
