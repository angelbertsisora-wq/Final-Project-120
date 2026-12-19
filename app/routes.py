import os
from datetime import datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, send_from_directory, url_for

from app import db
from app.models import STATUSES, Task
from app.repository import TaskRepository

bp = Blueprint("tasks", __name__)

IMAGE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "images"))


@bp.route("/images/<path:filename>")
def image(filename):
    return send_from_directory(IMAGE_DIR, filename)


@bp.app_context_processor
def inject_statuses():
    return {"statuses": STATUSES}


def repository():
    return TaskRepository(db.session)


def parse_due_date(raw):
    raw = (raw or "").strip()
    if not raw:
        return None
    return datetime.strptime(raw, "%Y-%m-%d").date()


def read_form():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    assignee = request.form.get("assignee", "").strip()
    status = request.form.get("status", "").strip()
    due_raw = request.form.get("due_date", "")

    errors = []
    if not title:
        errors.append("A task needs a title.")
    if status not in STATUSES:
        errors.append("Choose a status of To Do, In Progress, or Done.")

    due_date = None
    try:
        due_date = parse_due_date(due_raw)
    except ValueError:
        errors.append("Use a valid due date.")

    return {
        "title": title,
        "description": description,
        "assignee": assignee,
        "status": status if status in STATUSES else "To Do",
        "due_date": due_date,
        "due_raw": due_raw,
        "errors": errors,
    }


@bp.route("/")
def index():
    status = request.args.get("status", "").strip()
    repo = repository()
    if status in STATUSES:
        tasks = repo.filter_by_status(status)
        active_filter = status
    else:
        tasks = repo.get_all()
        active_filter = "All"
    return render_template(
        "index.html",
        tasks=tasks,
        statuses=STATUSES,
        active_filter=active_filter,
    )


@bp.route("/tasks/<int:task_id>")
def detail(task_id):
    task = repository().get_by_id(task_id)
    if task is None:
        abort(404)
    return render_template("detail.html", task=task)


@bp.route("/tasks/new", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        form = read_form()
        if form["errors"]:
            for message in form["errors"]:
                flash(message, "error")
            return render_template("form.html", mode="create", form=form, task=None)

        task = Task(
            title=form["title"],
            description=form["description"],
            assignee=form["assignee"],
            status=form["status"],
            due_date=form["due_date"],
        )
        repository().add(task)
        flash("Task created.", "success")
        return redirect(url_for("tasks.detail", task_id=task.id))

    return render_template(
        "form.html",
        mode="create",
        form={"status": "To Do", "title": "", "description": "", "assignee": "", "due_raw": ""},
        task=None,
    )


@bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
def edit(task_id):
    task = repository().get_by_id(task_id)
    if task is None:
        abort(404)

    if request.method == "POST":
        form = read_form()
        if form["errors"]:
            for message in form["errors"]:
                flash(message, "error")
            return render_template("form.html", mode="edit", form=form, task=task)

        repository().update(
            task,
            title=form["title"],
            description=form["description"],
            assignee=form["assignee"],
            status=form["status"],
            due_date=form["due_date"],
        )
        flash("Task updated.", "success")
        return redirect(url_for("tasks.detail", task_id=task.id))

    form = {
        "title": task.title,
        "description": task.description,
        "assignee": task.assignee,
        "status": task.status,
        "due_raw": task.due_date.isoformat() if task.due_date else "",
    }
    return render_template("form.html", mode="edit", form=form, task=task)


@bp.route("/tasks/<int:task_id>/delete", methods=["POST"])
def delete(task_id):
    repo = repository()
    task = repo.get_by_id(task_id)
    if task is None:
        abort(404)
    repo.delete(task)
    flash("Task deleted.", "success")
    return redirect(url_for("tasks.index"))


@bp.app_errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404
