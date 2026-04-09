# Library Management System

Professional Flask-based Library Management System with MongoDB Atlas, Bootstrap 5, and Role-Based Access Control (RBAC).

## Features

- Authentication with Flask-Login and secure password hashing via Werkzeug.
- RBAC with two roles in MongoDB:
	- admin: full book CRUD, status management, view all users, analytics dashboard.
	- user: browse/search books, borrow books, view personal borrowed list.
- Blueprint-based architecture:
	- Auth routes
	- Admin routes
	- User routes
- MongoDB schema support:
	- Users: _id, username, email, password_hash, role, joined_at
	- Books: _id, title, author, isbn, category, status, borrowed_by, due_date, image_url
- Admin dashboard with stats from MongoDB aggregation:
	- Total Books
	- Overdue
	- Active Borrows
- Modern Bootstrap frontend:
	- Dark/Light mode toggle (LocalStorage)
	- User card gallery with client-side real-time search and category filtering
	- Bootstrap modals for adding/editing books without full page refresh
- Overdue highlighting for borrowed books past due date.
- Flash messaging for user feedback.
- Environment variable protection using python-dotenv.

## Project Structure

```text
Library-management-system/
├── app.py
├── models.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── blueprints/
│   ├── __init__.py
│   ├── auth.py
│   ├── admin.py
│   └── user.py
├── static/
│   ├── css/
│   │   └── styles.css
│   └── js/
│       ├── admin_dashboard.js
│       ├── theme.js
│       └── user_portal.js
└── templates/
		├── base.html
		├── login.html
		├── register.html
		├── admin_dashboard.html
		└── user_portal.html
```

## Setup

1. Create a virtual environment and activate it.
2. Install dependencies:

	 ```bash
	 pip install -r requirements.txt
	 ```

3. Configure environment:

	 ```bash
	 cp .env.example .env
	 ```

4. Update .env values:

- SECRET_KEY: random secret key
- MONGO_URI: your MongoDB Atlas connection string
- MONGO_DB_NAME: database name (default: library_management)

5. Run the app:

	 ```bash
	 python app.py
	 ```

Open http://127.0.0.1:5000 in your browser.

## Role Notes

- Public registration creates user accounts with role=user.
- Create an admin account directly in MongoDB by setting role=admin for a user document.