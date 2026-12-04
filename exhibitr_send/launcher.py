"""Start Send: local server on 127.0.0.1, shown in its own window.

If the native window can't start on this computer, Send opens the system
browser instead and keeps running until the user closes this program.
"""

import logging
import socket
import threading
import webbrowser

from werkzeug.serving import make_server

from .app import create_app
from .security import new_token

log = logging.getLogger("exhibitr_send")


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    # Werkzeug logs every request line, and the first one holds the launch token.
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    token = new_token()
    port = _free_port()
    server = make_server("127.0.0.1", port, create_app(token, port), threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    # The start URL carries the token once; never log it.
    start_url = f"http://127.0.0.1:{port}/start?t={token}"

    try:
        import webview  # pywebview

        webview.create_window("Exhibitr Send", start_url, width=1100, height=800)
        webview.start()
    except Exception as exc:  # window library missing or failed on this machine
        log.info("Opening Send in your web browser (%s).", type(exc).__name__)
        webbrowser.open(start_url)
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
