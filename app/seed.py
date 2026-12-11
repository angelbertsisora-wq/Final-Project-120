from datetime import date, timedelta

from app.models import Task
from app.repository import TaskRepository


def seed_if_empty(session):
    """Insert sample tasks only when the table has no rows yet."""
    repo = TaskRepository(session)
    if repo.get_all():
        return

    today = date.today()
    samples = [
        Task(
            title="Prepare the Docker demonstration",
            description="Walk through the Dockerfile, Compose services, port mapping, and the volume that keeps tasks after a restart.",
            assignee="Group member",
            status="In Progress",
            due_date=today + timedelta(days=3),
        ),
        Task(
            title="Explain the Repository pattern",
            description="Show TaskRepository in the source code and describe why routes do not query the database themselves.",
            assignee="Group member",
            status="To Do",
            due_date=today + timedelta(days=5),
        ),
        Task(
            title="Record the YouTube walkthrough",
            description="Capture the running application, a create-update-delete cycle, and the Docker lifecycle commands.",
            assignee="Group member",
            status="To Do",
            due_date=today + timedelta(days=7),
        ),
        Task(
            title="Review the project documentation",
            description="Check the Software Design Pattern Implementation section, the architecture diagram, and the README steps.",
            assignee="Group member",
            status="Done",
            due_date=today - timedelta(days=1),
        ),
    ]
    for task in samples:
        repo.add(task)
