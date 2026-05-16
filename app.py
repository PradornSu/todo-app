from flask import Flask, render_template, request, redirect, url_for, jsonify

app = Flask(__name__)

todos = []
next_id = 0

@app.route('/')
def index():
    return render_template('index.html', todos=todos)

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
        'completed': False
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
