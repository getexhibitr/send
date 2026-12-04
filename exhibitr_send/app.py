"""The Flask app. Screens are added by later backlog items."""

from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

from . import __version__, keystore, security, settings as settings_mod
from .paths import data_dir


def create_app(token: str, port: int, folder: Path | None = None) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024
    folder = folder or data_dir()
    security.install(app, token, port)

    keychain_ok = keystore.keychain_available()

    @app.context_processor
    def _common():
        mode = None
        if keychain_ok:
            try:
                mode = keystore.key_mode(keystore.get_key())
            except keystore.KeychainUnavailable:
                mode = None
        return {"version": __version__, "mode": mode}

    @app.before_request
    def _gate():
        if request.endpoint in ("start", "static"):
            return None
        if not keychain_ok:
            return render_template("keychain_missing.html"), 503
        if request.endpoint != "setup" and not _ready():
            return redirect(url_for("setup"))
        return None

    def _ready() -> bool:
        return keystore.key_mode(keystore.get_key()) is not None and settings_mod.load(folder).is_complete()

    @app.get("/")
    def home():
        return render_template("home.html")

    @app.route("/setup", methods=["GET", "POST"])
    def setup():
        current = settings_mod.load(folder)
        has_key = keystore.get_key() is not None
        errors: list[str] = []

        if request.method == "POST":
            new_key = request.form.get("api_key", "").strip()
            if new_key and keystore.key_mode(new_key) is None:
                errors.append("That doesn't look like an EasyPost API key. Copy the whole key from EasyPost, starting with EZ.")
            if not new_key and not has_key:
                errors.append("Paste your EasyPost API key.")

            ship_from = {f: request.form.get(f, "").strip() for f in settings_mod.ADDRESS_FIELDS}
            missing = [f for f in settings_mod.REQUIRED_ADDRESS if not ship_from[f]]
            if missing:
                errors.append("Fill in the ship-from name, street, city, state and ZIP.")

            units = request.form.get("units", "lb_oz")
            label_format = request.form.get("label_format", "4x6")
            if units not in settings_mod.UNITS or label_format not in settings_mod.LABEL_FORMATS:
                errors.append("Pick units and a label format.")

            current = settings_mod.Settings(ship_from=ship_from, units=units, label_format=label_format)
            if not errors:
                if new_key:
                    keystore.set_key(new_key)
                settings_mod.save(folder, current)
                return redirect(url_for("home"))

        return render_template(
            "setup.html",
            s=current,
            has_key=has_key,
            errors=errors,
            units=settings_mod.UNITS,
            formats=settings_mod.LABEL_FORMATS,
        ), (400 if errors else 200)

    return app
