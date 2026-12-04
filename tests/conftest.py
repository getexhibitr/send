import pytest
from flask.testing import FlaskClient

from exhibitr_send.app import create_app
from exhibitr_send.security import COOKIE

TOKEN = "test-token-not-a-secret"
PORT = 5123
HOST = f"127.0.0.1:{PORT}"
ORIGIN = f"http://{HOST}"


class LocalClient(FlaskClient):
    """Test client that talks to http://127.0.0.1:<port> like the real window."""

    def open(self, *args, **kwargs):
        kwargs.setdefault("base_url", ORIGIN)
        return super().open(*args, **kwargs)


@pytest.fixture
def app():
    app = create_app(TOKEN, PORT)
    app.test_client_class = LocalClient
    return app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def signed_in(client):
    client.set_cookie(COOKIE, TOKEN, domain="127.0.0.1")
    return client
