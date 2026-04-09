from functools import wraps

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

import models


user_bp = Blueprint("user", __name__, url_prefix="/user")


def user_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "user":
            abort(403)
        return view_func(*args, **kwargs)

    return wrapped


@user_bp.route("/portal")
@user_required
def portal():
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()

    books = models.mongo().list_books(search=search, category=category, serialized=True)
    categories = models.mongo().list_categories()

    return render_template(
        "user_portal.html",
        books=books,
        categories=categories,
        profile_mode=False,
    )


@user_bp.route("/borrow/<book_id>", methods=["POST"])
@user_required
def borrow_book(book_id):
    borrowed = models.mongo().borrow_book(book_id, current_user.id)
    if not borrowed:
        flash("This book is currently unavailable.", "danger")
        return redirect(url_for("user.portal"))

    flash("Book Borrowed!", "success")
    return redirect(url_for("user.portal"))


@user_bp.route("/my-books")
@user_required
def my_books():
    books = models.mongo().list_books(only_borrowed_by=current_user.id, serialized=True)
    categories = models.mongo().list_categories()

    return render_template(
        "user_portal.html",
        books=books,
        categories=categories,
        profile_mode=True,
    )
