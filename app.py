from flask import Flask, render_template, request, redirect, url_for, jsonify
import uuid

app = Flask(__name__)

todos = {}

@app.route('/')
def index():
    return render_template('index.html', todos=todos)

@app.route('/add', methods=['POST'])
def add_todo():
    title = request.form.get('title', '').strip()
    if not title:
        return redirect(url_for('index'))

    todo_id = str(uuid.uuid4())
    todos[todo_id] = {
        'id': todo_id,
        'title': title,
        'completed': False
    }
    return redirect(url_for('index'))

@app.route('/toggle/<todo_id>', methods=['POST'])
def toggle_todo(todo_id):
    if todo_id in todos:
        todos[todo_id]['completed'] = not todos[todo_id]['completed']
    return redirect(url_for('index'))

@app.route('/delete/<todo_id>', methods=['POST'])
def delete_todo(todo_id):
    if todo_id in todos:
        del todos[todo_id]
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
