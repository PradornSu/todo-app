import unittest
import app as app_module


class TestAddRoute(unittest.TestCase):
    def setUp(self):
        """Reset todos list before each test"""
        app_module.todos.clear()
        app_module.next_id = 0
        self.client = app_module.app.test_client()
        app_module.app.config['TESTING'] = True

    def test_add_todo_with_valid_title_and_priority(self):
        """Test adding a todo with title and priority"""
        response = self.client.post('/add', data={
            'title': 'Buy groceries',
            'priority': 'high'
        })

        self.assertEqual(response.status_code, 302)  # Redirect
        self.assertEqual(len(app_module.todos), 1)
        self.assertEqual(app_module.todos[0]['title'], 'Buy groceries')
        self.assertEqual(app_module.todos[0]['priority'], 'high')
        self.assertEqual(app_module.todos[0]['completed'], False)
        self.assertEqual(app_module.todos[0]['id'], 0)

    def test_add_todo_with_default_priority(self):
        """Test adding a todo with title only (priority defaults to 'medium')"""
        response = self.client.post('/add', data={
            'title': 'Write report'
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(app_module.todos), 1)
        self.assertEqual(app_module.todos[0]['title'], 'Write report')
        self.assertEqual(app_module.todos[0]['priority'], 'medium')

    def test_add_todo_with_empty_title(self):
        """Test adding a todo with empty title (should not add)"""
        response = self.client.post('/add', data={
            'title': '',
            'priority': 'low'
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(app_module.todos), 0)  # No todo added

    def test_add_todo_with_whitespace_only_title(self):
        """Test adding a todo with whitespace-only title (should not add)"""
        response = self.client.post('/add', data={
            'title': '   ',
            'priority': 'high'
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(app_module.todos), 0)  # No todo added

    def test_add_multiple_todos(self):
        """Test adding multiple todos with auto-incrementing IDs"""
        self.client.post('/add', data={'title': 'Task 1', 'priority': 'high'})
        self.client.post('/add', data={'title': 'Task 2', 'priority': 'low'})
        self.client.post('/add', data={'title': 'Task 3', 'priority': 'medium'})

        self.assertEqual(len(app_module.todos), 3)
        self.assertEqual(app_module.todos[0]['id'], 0)
        self.assertEqual(app_module.todos[1]['id'], 1)
        self.assertEqual(app_module.todos[2]['id'], 2)
        self.assertEqual(app_module.todos[1]['title'], 'Task 2')

    def test_add_todo_redirects_to_index(self):
        """Test that adding a todo redirects to index page"""
        response = self.client.post('/add', data={
            'title': 'Test todo'
        }, follow_redirects=False)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, '/')

    def test_add_todo_title_is_stripped(self):
        """Test that title whitespace is stripped"""
        self.client.post('/add', data={
            'title': '  Trimmed task  '
        })

        self.assertEqual(app_module.todos[0]['title'], 'Trimmed task')

    def test_add_todo_missing_form_data(self):
        """Test adding todo without any form data"""
        response = self.client.post('/add')

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(app_module.todos), 0)  # No todo added


class TestDeleteRoute(unittest.TestCase):
    def setUp(self):
        """Reset todos list and add test data before each test"""
        app_module.todos.clear()
        app_module.next_id = 0
        self.client = app_module.app.test_client()
        app_module.app.config['TESTING'] = True

        # Add test todos
        self.client.post('/add', data={'title': 'Task 1', 'priority': 'high'})
        self.client.post('/add', data={'title': 'Task 2', 'priority': 'medium'})
        self.client.post('/add', data={'title': 'Task 3', 'priority': 'low'})

    def test_delete_existing_todo(self):
        """Test deleting an existing todo"""
        response = self.client.post('/delete/1')

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(app_module.todos), 2)
        self.assertNotIn(1, [t['id'] for t in app_module.todos])

    def test_delete_first_todo(self):
        """Test deleting the first todo"""
        response = self.client.post('/delete/0')

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(app_module.todos), 2)
        self.assertEqual(app_module.todos[0]['title'], 'Task 2')
        self.assertEqual(app_module.todos[1]['title'], 'Task 3')

    def test_delete_last_todo(self):
        """Test deleting the last todo"""
        response = self.client.post('/delete/2')

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(app_module.todos), 2)
        self.assertEqual(app_module.todos[0]['title'], 'Task 1')
        self.assertEqual(app_module.todos[1]['title'], 'Task 2')

    def test_delete_middle_todo(self):
        """Test deleting a todo from the middle"""
        response = self.client.post('/delete/1')

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(app_module.todos), 2)
        self.assertEqual(app_module.todos[0]['id'], 0)
        self.assertEqual(app_module.todos[1]['id'], 2)

    def test_delete_nonexistent_todo(self):
        """Test deleting a todo that doesn't exist (should not cause error)"""
        response = self.client.post('/delete/999')

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(app_module.todos), 3)  # All todos still there

    def test_delete_redirects_to_index(self):
        """Test that deleting a todo redirects to index page"""
        response = self.client.post('/delete/0', follow_redirects=False)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, '/')

    def test_delete_all_todos_one_by_one(self):
        """Test deleting all todos sequentially"""
        self.client.post('/delete/0')
        self.assertEqual(len(app_module.todos), 2)

        self.client.post('/delete/1')
        self.assertEqual(len(app_module.todos), 1)

        self.client.post('/delete/2')
        self.assertEqual(len(app_module.todos), 0)

    def test_delete_preserves_other_todo_data(self):
        """Test that deleting a todo doesn't affect other todos' data"""
        self.client.post('/delete/1')

        self.assertEqual(app_module.todos[0]['title'], 'Task 1')
        self.assertEqual(app_module.todos[0]['priority'], 'high')
        self.assertEqual(app_module.todos[0]['completed'], False)

        self.assertEqual(app_module.todos[1]['title'], 'Task 3')
        self.assertEqual(app_module.todos[1]['priority'], 'low')
        self.assertEqual(app_module.todos[1]['completed'], False)


if __name__ == '__main__':
    unittest.main()
