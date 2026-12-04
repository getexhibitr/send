"""Where Send keeps its files on each computer.

Windows: %LOCALAPPDATA%\\Exhibitr\\Send
Mac:     ~/Library/Application Support/Send (under the Exhibitr author folder)
The EasyPost key is never stored here; it lives in the OS keychain.
"""

from pathlib import Path

from platformdirs import user_data_dir

APP_NAME = "Send"
APP_AUTHOR = "Exhibitr"


def data_dir() -> Path:
    path = Path(user_data_dir(APP_NAME, APP_AUTHOR))
    path.mkdir(parents=True, exist_ok=True)
    return path
