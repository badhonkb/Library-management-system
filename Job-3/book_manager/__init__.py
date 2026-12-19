import os

import click
from flask import Flask, redirect, render_template, url_for
from flask_wtf.csrf import CSRFError, CSRFProtect
from mysql.connector import Error

from . import auth, books, db
from .dao import SchemaDAO


def create_app():
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY"),
        MYSQL_HOST=os.getenv("MYSQL_HOST", "127.0.0.1"),
        MYSQL_PORT=int(os.getenv("MYSQL_PORT", "3306")),
        MYSQL_USER=os.getenv("MYSQL_USER", "root"),
        MYSQL_PASSWORD=os.getenv("MYSQL_PASSWORD", ""),
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("Set SECRET_KEY in your .env file before running the app.")

    app.register_blueprint(auth.bp)
    app.register_blueprint(books.bp)
    app.teardown_appcontext(db.close_db)
    CSRFProtect(app)

    @app.get("/")
    def home():
        return redirect(url_for("books.index"))

    @app.cli.command("init-db")
    def init_db_command():
        """Create the MySQL database and tables from schema.sql."""
        try:
            SchemaDAO.initialize()
        except Error as error:
            raise click.ClickException(f"Could not initialize MySQL. {error}") from error
        click.echo("MySQL database and tables are ready.")

    @app.errorhandler(CSRFError)
    def invalid_form(error):
        return render_template(
            "error.html", heading="Form expired", message="Open the form again and submit it."
        ), 400

    @app.errorhandler(404)
    def not_found(error):
        return render_template(
            "error.html", heading="Page unavailable", message=error.description
        ), 404

    @app.errorhandler(Error)
    def database_error(error):
        app.logger.error("MySQL operation failed: %s", error)
        return render_template(
            "error.html",
            heading="Database unavailable",
            message="Check that MySQL is running and that you have run the init-db command.",
        ), 503

    return app
