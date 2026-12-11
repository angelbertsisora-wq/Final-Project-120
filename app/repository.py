from app.models import Task


class TaskRepository:
    """All task database operations live here.

    Routes and templates never query PostgreSQL directly. They ask this
    class for tasks, which keeps data access in one place.
    """

    def __init__(self, session):
        self.session = session

    def get_all(self):
        return self.session.query(Task).order_by(Task.created_at.desc()).all()

    def filter_by_status(self, status):
        return (
            self.session.query(Task)
            .filter(Task.status == status)
            .order_by(Task.created_at.desc())
            .all()
        )

    def get_by_id(self, task_id):
        return self.session.get(Task, task_id)

    def add(self, task):
        self.session.add(task)
        self.session.commit()
        return task

    def update(self, task, title, description, assignee, status, due_date):
        task.title = title
        task.description = description
        task.assignee = assignee
        task.status = status
        task.due_date = due_date
        self.session.commit()
        return task

    def delete(self, task):
        self.session.delete(task)
        self.session.commit()
