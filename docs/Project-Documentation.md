# Task Desk

## Dockerized Task Management System

IT 120 — Integrative Programming and Technologies 2
Final Project, 1st Semester, 2026–2027

Option 2: a new web application, packaged and run with Docker.

Group members: add names before submission.

## 1. System overview

Task Desk is a browser application for tracking group work. A task has a title, a description, an assignee, a status, and an optional due date. The status is one of **To Do**, **In Progress**, or **Done**.

A person can:

- view every task, or filter the list by status
- open one task
- create a task
- update a task
- delete a task

There is no login. The assignee is a name typed into the form. That keeps the demonstration on Docker and the design pattern.

The first time the web container starts against an empty database, it creates the `tasks` table and inserts four sample tasks. Restarts keep the rows already stored in the database volume.

## 2. Technologies used

| Piece | Choice | Role |
| --- | --- | --- |
| Language | Python 3.12 | Application code |
| Web framework | Flask 3.1 | Routes, forms, and HTML rendering |
| Templates | Jinja | The pages the browser shows |
| ORM | Flask-SQLAlchemy | Maps the `Task` class to the `tasks` table |
| Database driver | psycopg2 | Connects Python to PostgreSQL |
| App server | Gunicorn | Serves Flask inside the container |
| Database | PostgreSQL 16 | Stores tasks |
| Containers | Docker and Docker Compose | Builds the web image and runs both services |

Pages live in `app/templates`. Styles live in `app/static/style.css`.

## 3. Docker architecture

Docker Client is the `docker` command. It talks to Docker Engine, which builds images and runs containers. An image is the packaged filesystem and start command. A container is a running instance of an image. This project does not push an image to a registry. The image is built locally from the Dockerfile.

Task Desk uses two containers:

```
Browser  --port 8000-->  taskdesk-web  --hostname db-->  taskdesk-db
                              Flask                         PostgreSQL
                                                            |
                                                            pgdata volume
```

The diagram file is [repository-pattern.svg](repository-pattern.svg). It shows both the request path and the Repository pattern.

### Dockerfile

`Dockerfile` builds the web image:

1. Start from `python:3.12-slim`.
2. Copy `requirements.txt` and install the Python packages.
3. Copy the application source.
4. Listen on port 8000.
5. Start Gunicorn with `wsgi:app`.

`wsgi.py` imports the Flask app, creates the tables, and seeds sample tasks when the table is empty. It retries the connection so a slow database does not crash the first boot. The database engine checks a connection before using it, so restarting the database container does not leave the web container holding a closed connection.

### Docker Compose

`docker-compose.yml` defines two services.

- **db** uses the `postgres:16` image. The database name, user, and password come from `.env`. The named volume `pgdata` is mounted at `/var/lib/postgresql/data`. A health check runs `pg_isready` until PostgreSQL accepts connections.
- **web** builds the local Dockerfile. It publishes host port 8000 to container port 8000. `DATABASE_URL` uses the `postgresql+psycopg2` driver and the hostname `db`, which Compose places on the same network. The web service waits until the database health check passes.

`docker compose down` removes the containers and keeps `pgdata`. The next `docker compose up -d` shows the same tasks. `docker compose down -v` deletes the volume and the saved tasks.

### Environment variables

| Variable | Used by | Purpose |
| --- | --- | --- |
| `POSTGRES_DB` | PostgreSQL | Database name |
| `POSTGRES_USER` | PostgreSQL | Database user |
| `POSTGRES_PASSWORD` | PostgreSQL and `DATABASE_URL` | Database password |
| `DATABASE_URL` | Flask | Full connection string for the web container |
| `SECRET_KEY` | Flask | Signs session data used by flash messages |

`.env.example` lists the names with placeholders. The real `.env` stays out of Git.

### Containerization and virtual machines

A virtual machine virtualizes hardware and boots a full guest operating system. A container shares the host kernel and packages the application with the libraries it needs. Docker fits this project because the Flask process and PostgreSQL start together, with the same port, password, and volume, on any computer that has Docker Desktop.

## 4. Implementation

### Data model

`app/models.py` defines `Task`. Columns: `id`, `title`, `description`, `assignee`, `status`, `due_date`, `created_at`. Allowed statuses are `To Do`, `In Progress`, and `Done`.

### Pages

`app/routes.py` handles the browser:

| Method and path | Action |
| --- | --- |
| `GET /` | List tasks. `?status=` filters the list. |
| `GET /tasks/<id>` | Show one task. |
| `GET /tasks/new` and `POST /tasks/new` | Create a task. |
| `GET /tasks/<id>/edit` and `POST /tasks/<id>/edit` | Update a task. |
| `POST /tasks/<id>/delete` | Delete a task. |

The title is required. The status must be one of the three allowed values. An empty due date is stored as no date.

Routes validate the form, then call the repository. They do not run SQL.

```python
repo = repository()
if status in STATUSES:
    tasks = repo.filter_by_status(status)
else:
    tasks = repo.get_all()
```

Creating a task builds a `Task` object and hands it to the repository:

```python
task = Task(
    title=form["title"],
    description=form["description"],
    assignee=form["assignee"],
    status=form["status"],
    due_date=form["due_date"],
)
repository().add(task)
```

## 5. Testing results

Verified on December 11, 2026 with Docker Engine 29.9.3.

- `docker compose up --build -d` built the image `finalproject-web` and started `postgres:16`.
- `docker compose ps` showed `taskdesk-web` publishing `0.0.0.0:8000->8000/tcp` and `taskdesk-db` healthy. The database port is not published to the host. The browser reaches PostgreSQL only through the web container.
- The named volume is `finalproject_pgdata`.
- In the browser, a task titled “Print the demo checklist” was created, then found with the To Do filter. Editing changed the title to “Print the demo checklist today” and the status to Done. Deleting “Record the YouTube walkthrough” removed that task from the list. Opening a task id that does not exist shows the not-found page. A form with an empty title and a status outside the three allowed values returns both error messages.
- `docker restart taskdesk-db` returned the database to healthy. The next request to http://localhost:8000/ responded with HTTP 200. The edited task was still in PostgreSQL. The deleted task was still gone.
- `docker stop taskdesk-web` and `docker start taskdesk-web` stop and start the web container. After start, http://localhost:8000/ responds again.

Screenshots of the pages, the image list, the running services, and the volume are in the `screenshots` folder.

## Software Design Pattern Implementation

### 1. Selected Design Pattern

Repository pattern.

### 2. Purpose

The Repository pattern puts every read and write of a particular kind of data behind one class. The rest of the application asks that class for objects. It does not assemble queries in the pages that happen to need the data.

### 3. Reason for Selection

Task Desk’s main job is storing and retrieving tasks. The brief lists the Repository pattern for database operations in systems such as inventory or student records. The same split fits tasks.

Flask routes and Jinja templates already separate the page from the request. That structure is easy to mistake for “we used the framework.” `TaskRepository` is a class this project defines. The demonstration can open `app/repository.py` and show the methods the pages call.

### 4. Implementation

- `Task` in `app/models.py` is the object the rest of the application understands.
- `TaskRepository` in `app/repository.py` is the only class that queries the `tasks` table.
- Each route builds a repository with the current database session: `TaskRepository(db.session)`.
- List, detail, create, edit, and delete call `get_all`, `filter_by_status`, `get_by_id`, `add`, `update`, or `delete`.
- Templates receive `Task` objects and render them. They do not talk to PostgreSQL.

`app/seed.py` also goes through `TaskRepository.add` when it inserts the sample tasks. Startup seeding uses the same door as the pages.

### 5. Code Implementation

The repository owns the queries and the commits:

```python
class TaskRepository:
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
```

A route asks for one task and stops if the repository returns nothing. The missing-task check stays in the route because it is an HTTP concern (404), not a query:

```python
task = repository().get_by_id(task_id)
if task is None:
    abort(404)
```

Updating a task passes the new field values into the repository. The route does not assign columns or call `commit`:

```python
repository().update(
    task,
    title=form["title"],
    description=form["description"],
    assignee=form["assignee"],
    status=form["status"],
    due_date=form["due_date"],
)
```

### 6. Architecture or Diagram

![Repository pattern](repository-pattern.svg)

```mermaid
flowchart LR
  browser[Browser] -->|"localhost:8000"| routes[TaskRoutes]
  routes --> views[JinjaTemplates]
  routes --> repo[TaskRepository]
  repo --> db[PostgresContainer]
  db --> volume[pgdataVolume]
```

The browser sends HTTP to the web container on port 8000. The route validates the request, calls `TaskRepository`, and renders a template. The repository reads and writes `Task` rows in PostgreSQL. PostgreSQL stores its files on the `pgdata` volume.

### 7. Benefits and Limitations

**Benefits**

- The query for “tasks with this status” exists once. Every filter on the home page uses `filter_by_status`.
- A change to how tasks are ordered, or a later move to another database API, is confined to `app/repository.py`. The templates stay the same.
- The pattern is visible in the file the group opens during the presentation. The methods line up with create, view, update, and delete.

**Limitations**

- The application is small, so the extra class is more structure than the current number of queries strictly needs.
- `TaskRepository` still uses the SQLAlchemy session. It organizes data access. It does not make the application independent of SQLAlchemy by itself.
- Form rules, such as “a title is required,” live in the route. They are not inside the repository. Someone reading only `repository.py` will not see those rules.

## 6. Demonstration script

Record the screen with the project folder, a terminal, and the browser. Speak through the points below. The numbering matches the project brief.

### System and design pattern

1. Introduce Task Desk as a task list for the group: create tasks, assign them, and move them across To Do, In Progress, and Done.
2. The selected pattern is the Repository pattern.
3. Its purpose is to keep database access in one class. It fits because the system is a set of task records.
4. Show `docs/repository-pattern.svg`. Trace browser, routes, templates, `TaskRepository`, PostgreSQL, and the volume.
5. Open `app/repository.py` and point at `get_all`, `filter_by_status`, `add`, `update`, and `delete`. Open the list route in `app/routes.py` and show that it calls the repository instead of writing a query.
6. In the browser, filter by status (that calls `filter_by_status`), create a task (that calls `add`), edit it (that calls `update`), and delete a different sample task (that calls `delete`).
7. Explain the benefit: the pages stay stable if the query changes. State the limit: validation still lives in the route, and the repository still depends on SQLAlchemy.

### Docker

8. A container shares the host kernel and packages this app with its libraries. Docker is used so Flask and PostgreSQL start together from one Compose file.
9. Open the Dockerfile and read each instruction: base image, install requirements, copy source, expose 8000, start Gunicorn.
10. Run `docker compose up --build -d` and show the image build finish. Run `docker images`.
11. Show `docker-compose.yml`: service `web` and service `db`, the health check, and `depends_on`.
12. Run `docker compose ps` and `docker ps`.
13. Point at `8000:8000` in the Compose file, then open http://localhost:8000.
14. Point at the `pgdata` volume. Run `docker volume ls`. Create a task with a distinct title. Run `docker restart taskdesk-db`, wait until the page loads, and show that the task is still there. Explain that `docker compose down` keeps the volume, and `docker compose down -v` deletes it.
15. Run `docker logs taskdesk-web`, `docker inspect taskdesk-web`, `docker stop taskdesk-web`, `docker start taskdesk-web`, and `docker ps -a` at a moment when a container is stopped. If you remove a container, bring the stack back with `docker compose up -d`.
16. Create or edit a task in the browser, then show a row in the database:

    ```bash
    docker exec taskdesk-db psql -U taskuser -d taskdb -c "SELECT id, title, status FROM tasks ORDER BY id;"
    ```

    The user name and database name must match `.env`.
17. Advantages: one command, the same setup for every member, and data that survives a restart. Limitations: Docker Desktop has to be running, the first build downloads images, and deleting the volume deletes the tasks.

Upload the recording to YouTube as Public or Unlisted. Submit the link, not the video file.
