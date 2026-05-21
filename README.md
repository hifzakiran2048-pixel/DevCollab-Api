# DevCollab Platform

DevCollab is a simple FastAPI backend made for learning how real collaboration apps work.
Think of it as a small practice version of GitHub Projects, Trello tasks, and task comments in one place.

This project is intentionally kept beginner-friendly. The code is split into small files, each file has a clear job, and the database starts automatically with SQLite so you can focus on learning the backend flow first.

## Features

- Create an account and log in
- Use token-based protected routes
- Create projects or workspaces
- Add members with roles
- Create and assign tasks
- Move tasks through statuses
- Add comments to tasks
- Save everything in a local SQLite database

## Project Structure

```text
app/
  main.py             # App starts here
  database.py         # Creates the SQLite database and tables
  schemas.py          # Defines the data the API accepts
  repositories.py     # Handles database queries
  auth_utils.py       # Handles login tokens and permissions
  routes/             # Keeps endpoints grouped by feature
```

## Design Principles Used

The project uses SOLID ideas in a light, beginner-friendly way:

- Single responsibility: each file has one main purpose.
- Open/closed: you can add new endpoints without changing every old file.
- Dependency inversion: routes use repository classes instead of writing SQL everywhere.
- Simple interfaces: request models stay in `schemas.py`, and database work stays in `repositories.py`.

The goal is not to look like a big company codebase. The goal is to make the project easy to read, easy to change, and useful for practice.

## Setup

First, create and activate a virtual environment:

```powershell
python -m venv venv
venv\Scripts\activate
```

Then install the required packages:

```powershell
pip install -r requirements.txt
```

## Run

Start the API server:

```powershell
venv\Scripts\uvicorn.exe app.main:app --reload
```

Now open this URL in your browser:

```text
http://127.0.0.1:8000/docs
```

When the app starts, it creates `devcollab.db` automatically. You do not need to install or configure PostgreSQL for this beginner version.

## Auth

After you register a user, call `/login` and copy the `access_token`.
For protected routes, send it like this:

```text
Authorization: Bearer YOUR_TOKEN
```

## Main Endpoints

These are the main routes to try from the FastAPI docs page:

- `POST /register`
- `POST /login`
- `GET /users`
- `GET /projects`
- `POST /projects`
- `GET /projects/{project_id}/members`
- `POST /projects/{project_id}/members`
- `PATCH /projects/{project_id}/members/{user_id}`
- `GET /projects/{project_id}/tasks`
- `POST /projects/{project_id}/tasks`
- `PATCH /tasks/{task_id}`
- `GET /tasks/{task_id}/comments`
- `POST /tasks/{task_id}/comments`
