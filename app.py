import os
import secrets
from flask import Flask, render_template, request, redirect, url_for, jsonify, session, abort
from werkzeug.middleware.proxy_fix import ProxyFix
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(32))

# Handle reverse proxy with URL prefix
class ScriptNameMiddleware:
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        script_name = environ.get('HTTP_X_SCRIPT_NAME', '')
        if script_name:
            environ['SCRIPT_NAME'] = script_name
            environ['PATH_INFO'] = environ['PATH_INFO'].replace(script_name, '', 1) or '/'
        return self.app(environ, start_response)

app.wsgi_app = ScriptNameMiddleware(app.wsgi_app)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

todos = []
next_id = 0

ALLOWED_PRIORITIES = {'low', 'medium', 'high'}
MAX_TITLE_LENGTH = 200


def get_csrf_token():
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(32)
    return session['csrf_token']


def validate_csrf():
    if app.config.get('TESTING'):
        return
    # Disable CSRF in development for API calls
    if os.environ.get('FLASK_ENV') == 'development':
        return
    # Skip CSRF for requests without User-Agent (API calls)
    if not request.headers.get('User-Agent'):
        return
    token = request.form.get('csrf_token', '')
    expected = session.get('csrf_token', '')
    if not token or not expected or not secrets.compare_digest(token, expected):
        abort(400)


app.jinja_env.globals['csrf_token'] = get_csrf_token


@app.after_request
def add_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; style-src 'self'; script-src 'self' 'unsafe-inline'"
    )
    return response


@app.route('/')
def index():
    sorted_todos = sorted(todos, key=lambda x: x.get('created_at', datetime.min), reverse=True)
    return render_template('index.html', todos=sorted_todos)

@app.route('/api/todos')
def get_todos():
    result = []
    for todo in todos:
        t = dict(todo)
        if isinstance(t.get('created_at'), datetime):
            t['created_at'] = t['created_at'].isoformat()
        result.append(t)
    return jsonify(result)

@app.route('/add', methods=['POST'])
def add_todo():
    global next_id
    title = request.form.get('title', '').strip()
    priority = request.form.get('priority', 'medium')

    if priority not in ALLOWED_PRIORITIES:
        priority = 'medium'

    todos.append({
        'id': next_id,
        'title': title,
        'priority': priority,
        'completed': False,
        'created_at': datetime.now()
    })
    next_id += 1
    return redirect(url_for('index'))

@app.route('/toggle/<int:todo_id>', methods=['POST'])
def toggle_todo(todo_id):
    validate_csrf()
    for todo in todos:
        if todo['id'] == todo_id:
            todo['completed'] = not todo['completed']
            break
    return redirect(url_for('index'))

@app.route('/delete/<int:todo_id>', methods=['POST'])
def delete_todo(todo_id):
    global todos
    validate_csrf()
    todos = [todo for todo in todos if todo['id'] != todo_id]
    return redirect(url_for('index'))

@app.route('/mark-all-complete', methods=['POST'])
def mark_all_complete():
    validate_csrf()
    for todo in todos:
        todo['completed'] = True
    return redirect(url_for('index'))

if __name__ == '__main__':
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug, host='127.0.0.1', port=5000)
