"""The Flask app. Screens are added by later backlog items."""

from flask import Flask, render_template

from . import __version__, security


def create_app(token: str, port: int) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024
    security.install(app, token, port)

    @app.context_processor
    def _version():
        return {"version": __version__}

    @app.get("/")
    def home():
        return render_template("home.html")

    return app
