from datetime import datetime, timezone

from app import db

STATUSES = ("To Do", "In Progress", "Done")


class Task(db.Model):
    """A single piece of work tracked by the application."""

    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    assignee = db.Column(db.String(120), nullable=False, default="")
    status = db.Column(db.String(32), nullable=False, default="To Do")
    due_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )

    def __repr__(self):
        return f"<Task {self.id} {self.title!r}>"
