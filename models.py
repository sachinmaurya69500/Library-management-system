from datetime import datetime, timedelta, timezone

from bson import ObjectId
from flask_login import UserMixin
from pymongo import MongoClient, ReturnDocument


class User(UserMixin):
    def __init__(self, document):
        self.id = str(document["_id"])
        self.username = document["username"]
        self.email = document["email"]
        self.password_hash = document["password_hash"]
        self.role = document.get("role", "user")
        self.joined_at = document.get("joined_at")

    def get_id(self):
        return self.id


class MongoModels:
    def __init__(self, mongo_uri, db_name):
        self.client = MongoClient(mongo_uri)
        self.db = self.client[db_name]
        self.users = self.db["users"]
        self.books = self.db["books"]
        self._ensure_indexes()

    def _ensure_indexes(self):
        self.users.create_index("email", unique=True)
        self.users.create_index("username", unique=True)
        self.books.create_index([("title", "text"), ("author", "text"), ("category", "text")])

    def create_user(self, username, email, password_hash, role="user"):
        payload = {
            "username": username,
            "email": email,
            "password_hash": password_hash,
            "role": role,
            "joined_at": datetime.now(timezone.utc),
        }
        result = self.users.insert_one(payload)
        return str(result.inserted_id)

    def get_user_by_id(self, user_id):
        if not ObjectId.is_valid(user_id):
            return None
        return self.users.find_one({"_id": ObjectId(user_id)})

    def get_user_by_email(self, email):
        return self.users.find_one({"email": email})

    def get_all_users(self):
        docs = list(self.users.find().sort("joined_at", -1))
        for doc in docs:
            doc["_id"] = str(doc["_id"])
        return docs

    def create_book(self, data):
        payload = {
            "title": data.get("title", "").strip(),
            "author": data.get("author", "").strip(),
            "isbn": data.get("isbn", "").strip(),
            "category": data.get("category", "General").strip() or "General",
            "status": data.get("status", "Available"),
            "borrowed_by": None,
            "due_date": None,
            "image_url": data.get("image_url", "").strip(),
        }
        result = self.books.insert_one(payload)
        return self.get_book_by_id(str(result.inserted_id), serialized=True)

    def update_book(self, book_id, data):
        if not ObjectId.is_valid(book_id):
            return None

        update_fields = {
            "title": data.get("title", "").strip(),
            "author": data.get("author", "").strip(),
            "isbn": data.get("isbn", "").strip(),
            "category": data.get("category", "General").strip() or "General",
            "image_url": data.get("image_url", "").strip(),
        }

        status = data.get("status")
        if status in {"Available", "Borrowed"}:
            update_fields["status"] = status
            if status == "Available":
                update_fields["borrowed_by"] = None
                update_fields["due_date"] = None

        updated = self.books.find_one_and_update(
            {"_id": ObjectId(book_id)},
            {"$set": update_fields},
            return_document=ReturnDocument.AFTER,
        )
        if not updated:
            return None
        return self.serialize_book(updated)

    def delete_book(self, book_id):
        if not ObjectId.is_valid(book_id):
            return False
        result = self.books.delete_one({"_id": ObjectId(book_id)})
        return result.deleted_count == 1

    def get_book_by_id(self, book_id, serialized=False):
        if not ObjectId.is_valid(book_id):
            return None
        doc = self.books.find_one({"_id": ObjectId(book_id)})
        if not doc:
            return None
        return self.serialize_book(doc) if serialized else doc

    def list_books(self, search="", category="", only_borrowed_by=None, serialized=False):
        query = {}

        if search:
            regex = {"$regex": search, "$options": "i"}
            query["$or"] = [
                {"title": regex},
                {"author": regex},
                {"isbn": regex},
                {"category": regex},
            ]

        if category:
            query["category"] = category

        if only_borrowed_by:
            if not ObjectId.is_valid(only_borrowed_by):
                return []
            query["borrowed_by"] = ObjectId(only_borrowed_by)

        docs = list(self.books.find(query).sort("title", 1))
        if serialized:
            return [self.serialize_book(doc) for doc in docs]
        return docs

    def list_categories(self):
        categories = [category for category in self.books.distinct("category") if category]
        return sorted(categories)

    def borrow_book(self, book_id, user_id, days=14):
        if not ObjectId.is_valid(book_id) or not ObjectId.is_valid(user_id):
            return None

        due_date = datetime.now(timezone.utc) + timedelta(days=days)
        updated = self.books.find_one_and_update(
            {"_id": ObjectId(book_id), "status": "Available"},
            {
                "$set": {
                    "status": "Borrowed",
                    "borrowed_by": ObjectId(user_id),
                    "due_date": due_date,
                }
            },
            return_document=ReturnDocument.AFTER,
        )
        if not updated:
            return None
        return self.serialize_book(updated)

    def set_book_status(self, book_id, status):
        if not ObjectId.is_valid(book_id) or status not in {"Available", "Borrowed"}:
            return None

        update_fields = {"status": status}
        if status == "Available":
            update_fields["borrowed_by"] = None
            update_fields["due_date"] = None

        updated = self.books.find_one_and_update(
            {"_id": ObjectId(book_id)},
            {"$set": update_fields},
            return_document=ReturnDocument.AFTER,
        )
        if not updated:
            return None
        return self.serialize_book(updated)

    def dashboard_stats(self):
        now = datetime.now(timezone.utc)
        pipeline = [
            {
                "$facet": {
                    "total_books": [{"$count": "count"}],
                    "active_borrows": [{"$match": {"status": "Borrowed"}}, {"$count": "count"}],
                    "overdue": [
                        {"$match": {"status": "Borrowed", "due_date": {"$lt": now}}},
                        {"$count": "count"},
                    ],
                }
            }
        ]
        result = list(self.books.aggregate(pipeline))[0]

        def count_of(key):
            return result[key][0]["count"] if result[key] else 0

        return {
            "total_books": count_of("total_books"),
            "active_borrows": count_of("active_borrows"),
            "overdue": count_of("overdue"),
        }

    @staticmethod
    def _normalize_due_date(due_date):
        if due_date and due_date.tzinfo is None:
            return due_date.replace(tzinfo=timezone.utc)
        return due_date

    def serialize_book(self, book_doc):
        due_date = self._normalize_due_date(book_doc.get("due_date"))
        now = datetime.now(timezone.utc)
        overdue = bool(due_date and due_date < now)

        return {
            "_id": str(book_doc["_id"]),
            "title": book_doc.get("title", ""),
            "author": book_doc.get("author", ""),
            "isbn": book_doc.get("isbn", ""),
            "category": book_doc.get("category", "General"),
            "status": book_doc.get("status", "Available"),
            "borrowed_by": str(book_doc["borrowed_by"]) if book_doc.get("borrowed_by") else None,
            "due_date": due_date.strftime("%Y-%m-%d") if due_date else None,
            "image_url": book_doc.get("image_url", ""),
            "overdue": overdue,
        }


_mongo = None


def init_db(mongo_uri, db_name):
    global _mongo
    _mongo = MongoModels(mongo_uri, db_name)


def mongo():
    if _mongo is None:
        raise RuntimeError("Database not initialized.")
    return _mongo


def get_user_by_id(user_id):
    doc = mongo().get_user_by_id(user_id)
    if not doc:
        return None
    return User(doc)
