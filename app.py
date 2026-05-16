from flask import Flask, render_template, request, redirect, url_for, jsonify
from werkzeug.middleware.proxy_fix import ProxyFix
from datetime import datetime

app = Flask(__name__)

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

@app.route('/')
def index():
    sorted_todos = sorted(todos, key=lambda x: x.get('created_at', datetime.now()), reverse=True)
    return render_template('index.html', todos=sorted_todos)

@app.route('/api/todos')
def get_todos():
    return jsonify(todos)

@app.route('/add', methods=['POST'])
def add_todo():
    global next_id
    title = request.form.get('title', '').strip()
    priority = request.form.get('priority', 'medium')
    if not title:
        return redirect(url_for('index'))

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
    for todo in todos:
        if todo['id'] == todo_id:
            todo['completed'] = not todo['completed']
            break
    return redirect(url_for('index'))

@app.route('/delete/<int:todo_id>', methods=['POST'])
def delete_todo(todo_id):
    global todos
    todos = [todo for todo in todos if todo['id'] != todo_id]
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
