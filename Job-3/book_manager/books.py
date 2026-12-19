from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from .dao import BookDAO

bp = Blueprint("books", __name__, url_prefix="/books")
MAX_NUMBER = 2_147_483_647


@bp.before_app_request
def require_login():
    if request.blueprint == bp.name and g.user is None:
        flash("Please log in to access the books.", "error")
        return redirect(url_for("auth.login"))


@bp.get("/", strict_slashes=False)
def index():
    search = request.args.get("q", "").strip()
    return render_template("books/index.html", books=BookDAO.list_books(search), search=search)


@bp.route("/add", methods=("GET", "POST"))
def add():
    return book_form()


@bp.route("/<int:book_id>/edit", methods=("GET", "POST"))
def edit(book_id):
    return book_form(book_id)


@bp.post("/<int:book_id>/delete")
def delete(book_id):
    if not BookDAO.delete(book_id):
        abort(404, description="This book could not be found.")
    flash("Book deleted successfully.", "success")
    return redirect(url_for("books.index"))


def book_form(book_id=None):
    editing = book_id is not None
    form = {"quantity": 1}
    if editing:
        form = BookDAO.find(book_id)
        if form is None:
            abort(404, description="This book could not be found.")

    errors = {}
    if request.method == "POST":
        form = request.form
        book, errors = validate_book(form)
        if not errors:
            if editing:
                if not BookDAO.update(book_id, book):
                    abort(404, description="This book could not be found.")
                flash("Book updated successfully.", "success")
            else:
                BookDAO.create(book, g.user["id"])
                flash("Book added successfully.", "success")
            return redirect(url_for("books.index"))

    return render_template(
        "books/form.html", editing=editing, form=form, errors=errors
    ), 400 if errors else 200


def validate_book(form):
    book = {
        field: form.get(field, "").strip()
        for field in ("title", "description", "page_count", "author", "quantity")
    }
    errors = {}
    if not book["title"] or len(book["title"]) > 200:
        errors["title"] = "Enter a title of 1 to 200 characters."
    if not book["author"] or len(book["author"]) > 200:
        errors["author"] = "Enter an author of 1 to 200 characters."
    if len(book["description"]) > 5000:
        errors["description"] = "Enter a description of up to 5,000 characters."

    for field, label, minimum in (("page_count", "Number of pages", 1), ("quantity", "Quantity", 0)):
        raw = book[field]
        value = int(raw) if raw.isdecimal() and len(raw) <= 10 else -1
        if not minimum <= value <= MAX_NUMBER:
            errors[field] = f"{label} must be a whole number from {minimum} to {MAX_NUMBER:,}."
        else:
            book[field] = value

    return book, errors
