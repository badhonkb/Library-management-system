from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .dao import UserDAO

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.before_app_request
def load_logged_in_user():
    g.user = None
    user_id = session.get("user_id")
    if user_id is not None and request.endpoint != "static":
        g.user = UserDAO.find_by_id(user_id)
        if g.user is None:
            session.clear()


@bp.route("/register", methods=("GET", "POST"))
def register():
    if g.user is not None:
        return redirect(url_for("home"))

    username = ""
    errors = {}
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or len(username) > 80:
            errors["username"] = "Enter a username of 1 to 80 characters."
        if not password or len(password) > 256:
            errors["password"] = "Enter a password of 1 to 256 characters."
        if not errors:
            if UserDAO.create(username, generate_password_hash(password)):
                flash("Registration successful. You can now log in.", "success")
                return redirect(url_for("auth.login"))
            errors["username"] = "This username is already registered."

    return render_template(
        "auth/form.html", registering=True, username=username, errors=errors
    ), 400 if errors else 200


@bp.route("/login", methods=("GET", "POST"))
def login():
    if g.user is not None:
        return redirect(url_for("home"))

    username = ""
    errors = {}
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = None
        if 1 <= len(username) <= 80 and 1 <= len(password) <= 256:
            user = UserDAO.find_for_login(username)
        if user is not None and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("home"))
        errors["login"] = "Incorrect username or password."

    return render_template(
        "auth/form.html", registering=False, username=username, errors=errors
    ), 400 if errors else 200


@bp.post("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))
