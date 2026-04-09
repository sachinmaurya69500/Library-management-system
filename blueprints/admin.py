from functools import wraps

from flask import Blueprint, abort, jsonify, render_template, request
from flask_login import current_user, login_required

import models


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "admin":
            abort(403)
        return view_func(*args, **kwargs)

    return wrapped


@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    stats = models.mongo().dashboard_stats()
    books = models.mongo().list_books(serialized=True)
    users = models.mongo().get_all_users()
    categories = models.mongo().list_categories()
    return render_template(
        "admin_dashboard.html",
        stats=stats,
        books=books,
        users=users,
        categories=categories,
    )


@admin_bp.route("/books", methods=["POST"])
@admin_required
def add_book():
    data = request.get_json(silent=True) or request.form.to_dict()

    required = ["title", "author", "isbn", "category"]
    if any(not data.get(field, "").strip() for field in required):
        return jsonify({"ok": False, "message": "Missing required fields."}), 400

    book = models.mongo().create_book(data)
    return jsonify({"ok": True, "message": "Book added successfully.", "book": book}), 201


@admin_bp.route("/books/<book_id>", methods=["PUT"])
@admin_required
def edit_book(book_id):
    data = request.get_json(silent=True) or request.form.to_dict()
    book = models.mongo().update_book(book_id, data)
    if not book:
        return jsonify({"ok": False, "message": "Book not found."}), 404

    return jsonify({"ok": True, "message": "Book updated successfully.", "book": book})


@admin_bp.route("/books/<book_id>", methods=["DELETE"])
@admin_required
def delete_book(book_id):
    success = models.mongo().delete_book(book_id)
    if not success:
        return jsonify({"ok": False, "message": "Book not found."}), 404

    return jsonify({"ok": True, "message": "Book deleted successfully."})


@admin_bp.route("/books/<book_id>/status", methods=["POST"])
@admin_required
def change_status(book_id):
    data = request.get_json(silent=True) or request.form.to_dict()
    status = data.get("status", "")
    book = models.mongo().set_book_status(book_id, status)
    if not book:
        return jsonify({"ok": False, "message": "Invalid status or book not found."}), 400

    return jsonify({"ok": True, "message": "Book status updated.", "book": book})
