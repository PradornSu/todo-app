# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a simple Flask web application for managing a todo list. The app stores todos in-memory (no database), making it lightweight and easy to run locally for development and testing. It's currently deployed to production via Gunicorn + Nginx on a shared hosting server.

## Architecture

**Stack:**
- Backend: Flask 2.3.3 (Python)
- Frontend: HTML5, CSS3 (vanilla, no frameworks)
- WSGI Server: Gunicorn (production) / Flask dev server (development)
- Reverse Proxy: Nginx (production)
- Data Storage: In-memory list (todos lost on restart by design)

**How It Works:**
1. Flask stores all todos in a module-level `todos` list
2. Each todo has: `id` (auto-incrementing integer), `title`, `priority`, `completed` (boolean)
3. Routes handle GET (display), POST (add/toggle/delete)
4. HTML forms submit to endpoints which redirect back to `/`
5. Two WSGI middlewares handle production deployment:
   - `ScriptNameMiddleware` - Reads `X-Script-Name` header from Nginx to handle URL prefix routing at `/app/todo-app`
   - `ProxyFix` - Fixes forwarded headers (X-Forwarded-*) from reverse proxy

**Routes:**
- `GET /` - Display all todos
- `GET /api/todos` - Return todos as JSON
- `POST /add` - Add a new todo (form data: `title`, `priority`)
- `POST /toggle/<id>` - Toggle todo completion status
- `POST /delete/<id>` - Delete a todo

## Development Setup

```bash
# First time setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run locally (debug mode on port 5000)
source venv/bin/activate && python app.py
# OR
./run.sh
```

Access at `http://localhost:5000`

## Production Deployment

The app is deployed to production on `srv1453923.hstgr.cloud` and accessible at:
- **URL**: `http://srv1453923.hstgr.cloud/app/todo-app`

**Architecture:**
```
Nginx (port 80, reverse proxy)
  → /app/todo-app → Gunicorn (127.0.0.1:8000)
```

**Service Management:**
```bash
systemctl status todo-app       # Check status
systemctl restart todo-app      # Restart service
journalctl -u todo-app -f       # View logs
```

See `DEPLOYMENT.md` for complete production setup details.

## Development Commands

```bash
# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
pip install -r requirements.txt

# Run development server (debug mode, auto-reload)
python app.py

# Test API endpoints
curl http://localhost:5000/api/todos
curl -X POST http://localhost:5000/add -d "title=My Task&priority=high"
```

## Code Structure

**Backend** (`app.py`):
- Module-level `todos` list and `next_id` counter
- `ScriptNameMiddleware` + `ProxyFix` for production compatibility
- 5 routes: index, get_todos, add_todo, toggle_todo, delete_todo
- No database; todos are ephemeral

**Frontend** (`templates/index.html`, `static/style.css`):
- Single Jinja2 template with inline JavaScript
- Form submissions use traditional POST (no AJAX)
- Filter buttons for All/Incomplete todos
- Task counter display
- Responsive CSS Grid/Flexbox layout with gradient background

## Key Implementation Details

- **In-memory storage**: Todos are lost when the app restarts. This is intentional and suitable for this use case.
- **URL prefix handling**: The app can run at any URL prefix (e.g., `/app/todo-app`) by reading the `X-Script-Name` header. The `ScriptNameMiddleware` rewrites WSGI environ variables accordingly.
- **No validation**: Only empty string checks on input; no type validation or sanitization.
- **Priority field**: Added as dropdown (low/medium/high) but not yet used in filtering/sorting on frontend.

## Making Changes

**Add a new feature:**
1. Add Flask route in `app.py`
2. Update `index.html` template if needed
3. Add CSS styling in `static/style.css`
4. Test locally before deploying

**Deploy to production:**
After pushing changes, restart the service:
```bash
systemctl restart todo-app
```
Systemd will automatically pull the latest code and restart Gunicorn.
