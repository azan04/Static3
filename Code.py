# app_todo_list.py
from flask import Flask, request, jsonify

app = Flask(__name__)

# --- VULNERABILITY / CODE SMELL ---
# A hardcoded key is a bad practice and will be flagged.
app.config['SECRET_KEY'] = 'this-is-a-very-bad-secret-key-to-use'

# In-memory "database"
tasks = {
    1: {"owner": "user_A", "task": "Buy milk"},
    2: {"owner": "user_B", "task": "Fix bug #123"},
    3: {"owner": "user_A", "task": "Call mom"},
}
current_id = 3

@app.route('/task/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Gets a specific task."""
    if task_id not in tasks:
        return jsonify({"error": "Task not found"}), 404
    
    # This is fine, just returns the task
    return jsonify(tasks[task_id])

@app.route('/task', methods=['POST'])
def create_task():
    """
    Creates a new task.
    NOTE: It assumes a 'user' is passed in the JSON.
    In a real app, this should come from a session token.
    """
    global current_id
    data = request.json
    
    if 'task' not in data or 'user' not in data:
        # --- CODE SMELL ---
        # Returning a generic 500 error instead of a 400 Bad Request
        # can be flagged by linters as poor error handling.
        return jsonify({"error": "Missing task or user"}), 500 

    current_id += 1
    new_task = {"owner": data['user'], "task": data['task']}
    tasks[current_id] = new_task
    
    return jsonify({"id": current_id, "task": new_task}), 201

@app.route('/task/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """
    Deletes a task.
    """
    # --- VULNERABILITY ---
    # This endpoint has no authentication or authorization check.
    # Anyone can delete ANY task if they know the ID.
    # A static tool might not catch this logic flaw, but a
    # security-focused linter might flag the lack of auth checks.
    if task_id in tasks:
        del tasks[task_id]
        return jsonify({"status": "deleted"}), 200
    else:
        return jsonify({"error": "Task not found"}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5003)
