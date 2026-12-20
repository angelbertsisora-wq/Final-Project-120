# Task Desk

A small task management web application for the IT 120 final project. The browser talks to a Flask application in one container. Flask stores tasks in PostgreSQL in a second container. Docker Compose starts both.

The data-access code uses the Repository pattern. Pages never query the database themselves. They call `TaskRepository`.

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) with the Docker Compose plugin
- A web browser

Check the tools:

```bash
docker --version
docker compose version
```

## Configure

From this folder, copy the example environment file and set your own password and secret:

```bash
copy .env.example .env
```

Edit `.env`:

- `POSTGRES_DB` — database name
- `POSTGRES_USER` — database user
- `POSTGRES_PASSWORD` — database password
- `SECRET_KEY` — Flask secret used to sign flash messages

Do not commit `.env`. It is listed in `.gitignore`.

## Build and run

```bash
docker compose up --build -d
```

Open [http://localhost:8000](http://localhost:8000).

The first start creates the `tasks` table and inserts four sample tasks. Later starts keep whatever is already in the database volume.

## Use the application

- **All / To Do / In Progress / Done** filters the list.
- **New task** creates a task. The title is required.
- Open a task to see its assignee, due date, and description.
- **Edit task** updates those fields.
- **Delete** removes the task after a confirmation.

## Docker commands for the demonstration

| Purpose | Command |
| --- | --- |
| Check Docker version | `docker --version` |
| Check Docker Compose version | `docker compose version` |
| Build and run both services | `docker compose up --build -d` |
| List running Compose services | `docker compose ps` |
| List images | `docker images` |
| View web logs | `docker logs taskdesk-web` |
| View database logs | `docker logs taskdesk-db` |
| Inspect the web container | `docker inspect taskdesk-web` |
| Stop the web container | `docker stop taskdesk-web` |
| Start the web container again | `docker start taskdesk-web` |
| Remove the stopped web container | `docker rm taskdesk-web` |
| Recreate a removed container | `docker compose up -d` |
| Stop Compose services | `docker compose down` |
| List volumes | `docker volume ls` |

`docker rm` deletes a stopped container. It does not delete the image or the `pgdata` volume. `docker compose up -d` creates `taskdesk-web` again from the Compose file, and the saved tasks are still there.

`docker compose down` stops the containers and keeps the `pgdata` volume, so tasks are still there on the next `docker compose up -d`. Adding `-v` deletes that volume and the saved tasks.

Port **8000** on the host maps to port **8000** in the web container. The web container reaches PostgreSQL at the hostname `db` on the Compose network. That hostname is not published to the host.

## Design pattern

`app/repository.py` contains `TaskRepository`. The write-up is [docs/Task-Desk-Project-Documentation 1.1.docx.pdf](docs/Task-Desk-Project-Documentation%201.1.docx.pdf). Screenshots from a local run are in [screenshots](screenshots).

## Project layout

```
app/                Flask application
  models.py         Task table
  repository.py     TaskRepository (Repository pattern)
  routes.py         Pages and form handlers
  seed.py           Sample tasks for an empty database
  templates/        Browser pages
  static/style.css  Page styles
images/             Logo and back button shown on the pages
wsgi.py             Process entry point; creates tables on startup
Dockerfile          Web image
docker-compose.yml  Web service and PostgreSQL service
.env.example        Environment variable names
docs/               Project documentation and diagram
screenshots/        Captures from a local run of the app and Docker commands
```

## Group members

- Irvin O. Demonguitan
- Angelbert M. Sisora
