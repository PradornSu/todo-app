# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a simple Flask web application for managing a todo list. The app stores todos in-memory (no database), making it lightweight and easy to run locally for development and testing.

## Architecture

**Stack:**
- Backend: Flask (Python)
- Frontend: HTML5, CSS3 (vanilla, no frameworks)
- Data Storage: In-memory dictionary (todos stored as `{id: {...}}`)

**Key Files:**
- `app.py` - Flask application with routes for CRUD operations
- `templates/index.html` - Single-page template using Jinja2
- `static/style.css` - Responsive styling with gradient background
- `requirements.txt` - Python dependencies (Flask, Werkzeug)

**How It Works:**
1. Flask stores all todos in a module-level `todos` list
2. Each todo has: `id` (integer, auto-increment), `title`, `completed` (boolean)
3. Routes handle GET (display), POST (add/toggle/delete)
4. HTML forms submit to respective endpoints which redirect back to `/`
5. CSS includes mobile-responsive design and smooth transitions

**Routes:**
- `GET /` - Display all todos
- `POST /add` - Add a new todo (form data: title)
- `POST /toggle/<id>` - Toggle todo completion status
- `POST /delete/<id>` - Delete a todo

## Running the App

```bash
# First time setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run the app
./run.sh
# OR
source venv/bin/activate && python app.py
```

The app runs on `http://localhost:5000` or accessible via `http://srv1453923.hstgr.cloud:5000`

## Common Tasks

**Add a new feature:**
1. Add Flask route in `app.py`
2. Update HTML template in `templates/index.html`
3. Add CSS styling if needed in `static/style.css`

**Test the app manually:**
```bash
# Add todo
curl -X POST http://localhost:5000/add -d "title=My Task"

# View homepage
curl http://localhost:5000/
```

**Debug:**
- Flask debug mode is enabled by default in `app.py`
- Check `/tmp/flask.log` if running in background
- Use browser DevTools to inspect HTML/CSS

## Notes

- The `todos` dictionary is lost on app restart (by design)
- No authentication or validation beyond empty string checks
- CSS uses CSS Grid and Flexbox for layout
- Form submissions use POST with simple redirect pattern
- Each todo ID is a UUID string generated via `uuid.uuid4()`
