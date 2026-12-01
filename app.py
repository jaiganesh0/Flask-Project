"""
Task 4 - Flask Mini Project : Task Manager (CRUD web app)
Alfido Tech - Python Development Internship

Features
--------
* Flask routing + Jinja2 templates
* Form handling with GET (show form) and POST (save form)
* CRUD: Create, Read, Update, Delete tasks (stored in a JSON file - no database setup needed)
* Search + status filter on the home page
* Clean responsive UI using Bootstrap 5

Run locally :  pip install -r requirements.txt   then   python app.py
Open        :  http://127.0.0.1:5000
"""

import json
import os
import threading
from datetime import date

from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-in-production")  # needed for flash()

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "tasks.json")
lock = threading.Lock()  # prevents two requests writing the file at the same time

PRIORITIES = ["High", "Medium", "Low"]
STATUSES = ["Pending", "In Progress", "Completed"]


# ----------------------------------------------------------------------------
# Data layer - small helper functions to read / write the JSON file
# ----------------------------------------------------------------------------
def load_tasks():
    """Return the list of tasks. If the file is missing or broken, start with an empty list."""
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_tasks(tasks):
    """Write the full list of tasks back to the JSON file."""
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)


def next_id(tasks):
    """New id = highest existing id + 1 (so ids are never reused)."""
    return max((t["id"] for t in tasks), default=0) + 1


def find_task(tasks, task_id):
    """Return the task with the given id, or None."""
    return next((t for t in tasks if t["id"] == task_id), None)


def read_form():
    """Read and validate the submitted form. Returns (data, error_message)."""
    title = request.form.get("title", "").strip()
    data = {
        "title": title,
        "description": request.form.get("description", "").strip(),
        "priority": request.form.get("priority", "Medium"),
        "status": request.form.get("status", "Pending"),
        "due_date": request.form.get("due_date", ""),
    }
    if not title:
        return data, "Title is required."
    if len(title) > 80:
        return data, "Title must be 80 characters or fewer."
    if data["priority"] not in PRIORITIES or data["status"] not in STATUSES:
        return data, "Invalid priority or status."
    return data, None


# ----------------------------------------------------------------------------
# Routes
# ----------------------------------------------------------------------------
@app.route("/")
def index():
    """READ - show all tasks, with optional search (?q=) and status filter (?status=)."""
    tasks = load_tasks()
    q = request.args.get("q", "").strip().lower()
    status = request.args.get("status", "")

    if q:
        tasks = [t for t in tasks if q in t["title"].lower() or q in t["description"].lower()]
    if status in STATUSES:
        tasks = [t for t in tasks if t["status"] == status]

    all_tasks = load_tasks()
    stats = {s: sum(1 for t in all_tasks if t["status"] == s) for s in STATUSES}
    stats["Total"] = len(all_tasks)
    return render_template("index.html", tasks=tasks, stats=stats, q=q, status=status,
                           statuses=STATUSES, today=date.today().isoformat())


@app.route("/add", methods=["GET", "POST"])
def add_task():
    """CREATE - GET shows the empty form, POST saves the new task."""
    if request.method == "POST":
        data, error = read_form()
        if error:
            flash(error, "danger")
            return render_template("form.html", task=data, mode="Add", priorities=PRIORITIES, statuses=STATUSES)
        with lock:
            tasks = load_tasks()
            data["id"] = next_id(tasks)
            tasks.append(data)
            save_tasks(tasks)
        flash("Task added successfully!", "success")
        return redirect(url_for("index"))  # redirect after POST avoids duplicate submits on refresh
    blank = {"title": "", "description": "", "priority": "Medium", "status": "Pending", "due_date": ""}
    return render_template("form.html", task=blank, mode="Add", priorities=PRIORITIES, statuses=STATUSES)


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    """UPDATE - GET shows the form filled with old values, POST saves the changes."""
    with lock:
        tasks = load_tasks()
        task = find_task(tasks, task_id)
        if task is None:
            flash("Task not found.", "warning")
            return redirect(url_for("index"))
        if request.method == "POST":
            data, error = read_form()
            if error:
                flash(error, "danger")
                data["id"] = task_id
                return render_template("form.html", task=data, mode="Edit", priorities=PRIORITIES, statuses=STATUSES)
            task.update(data)
            save_tasks(tasks)
            flash("Task updated successfully!", "success")
            return redirect(url_for("index"))
    return render_template("form.html", task=task, mode="Edit", priorities=PRIORITIES, statuses=STATUSES)


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    """Quick action - mark a task as Completed."""
    with lock:
        tasks = load_tasks()
        task = find_task(tasks, task_id)
        if task:
            task["status"] = "Completed"
            save_tasks(tasks)
            flash(f"'{task['title']}' marked as completed.", "success")
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    """DELETE - only accepts POST so a link/crawler can never delete data by accident."""
    with lock:
        tasks = load_tasks()
        remaining = [t for t in tasks if t["id"] != task_id]
        if len(remaining) == len(tasks):
            flash("Task not found.", "warning")
        else:
            save_tasks(remaining)
            flash("Task deleted.", "info")
    return redirect(url_for("index"))


@app.errorhandler(404)
def not_found(_):
    return render_template("form.html", task=None, mode="404", priorities=[], statuses=[]), 404


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
