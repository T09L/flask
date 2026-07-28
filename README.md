# Flask Notes

A web application for saving and managing notes, with user authentication and live search.

## Features

- **User authentication** — registration and login with hashed passwords (Werkzeug)
- **Full CRUD** — create, read, update and delete notes
- **Live search** — autocomplete suggestions as you type, with debouncing and a JSON API endpoint
- **Authorization** — only the author can edit or delete their own notes
- **Session management** — protected routes via a custom `login_required` decorator

## Tech stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** Jinja2 templates, vanilla JavaScript, CSS

## Getting started

```bash
pip install -r requirements.txt
sqlite3 components.db < schema.sql
flask run --debug
```

Create a `.env` file in the project root:
