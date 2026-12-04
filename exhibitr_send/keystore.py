"""The EasyPost key lives only in the OS keychain.

Windows Credential Manager or macOS Keychain, through `keyring`. Never in a
settings file and never in a log. If no keychain is usable, Send refuses to
start (decision 2026-12-03 Keychain Fallback).
"""

import keyring
from keyring.errors import KeyringError

SERVICE = "Exhibitr Send"
ACCOUNT = "easypost_api_key"

# EasyPost key prefixes. Confirm both with real keys in ES-02.
TEST_PREFIX = "EZTK"
LIVE_PREFIX = "EZAK"


class KeychainUnavailable(Exception):
    pass


def keychain_available() -> bool:
    """True when a real keychain backend is present and answers."""
    backend = keyring.get_keyring()
    name = f"{type(backend).__module__}.{type(backend).__name__}"
    if name.startswith(("keyring.backends.fail", "keyring.backends.null")):
        return False
    if getattr(backend, "priority", 1) <= 0:
        return False
    try:
        keyring.get_password(SERVICE, ACCOUNT)
    except Exception:  # denied, locked or broken keychain
        return False
    return True


def get_key() -> str | None:
    try:
        return keyring.get_password(SERVICE, ACCOUNT)
    except KeyringError as exc:
        raise KeychainUnavailable(str(exc)) from exc


def set_key(key: str) -> None:
    try:
        keyring.set_password(SERVICE, ACCOUNT, key)
    except KeyringError as exc:
        raise KeychainUnavailable(str(exc)) from exc


def key_mode(key: str | None) -> str | None:
    """'test', 'live', or None when there is no key or the prefix is unknown."""
    if not key:
        return None
    if key.startswith(TEST_PREFIX):
        return "test"
    if key.startswith(LIVE_PREFIX):
        return "live"
    return None
