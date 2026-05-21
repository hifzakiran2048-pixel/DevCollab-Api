from sqlite3 import IntegrityError

from fastapi import HTTPException, status


VALID_ROLES = {"owner", "admin", "member", "viewer"}
EDITABLE_ROLES = {"admin", "member", "viewer"}
VALID_STATUSES = {"todo", "in_progress", "review", "done"}


def user_response(user):
    return {
        "id": user["id"],
        "username": user["username"],
        "email": user["email"],
    }


def project_response(project):
    return {
        "id": project["id"],
        "title": project["title"],
        "description": project["description"],
        "tech": project["tech"],
        "owner_id": project["owner_id"],
        "created_at": project["created_at"],
    }


def member_response(member):
    return {
        "id": member["id"],
        "project_id": member["project_id"],
        "user_id": member["user_id"],
        "username": member["username"],
        "email": member["email"],
        "role": member["role"],
        "created_at": member["created_at"],
    }


def task_response(task):
    return {
        "id": task["id"],
        "project_id": task["project_id"],
        "title": task["title"],
        "description": task["description"],
        "status": task["status"],
        "assigned_to": task["assigned_to"],
        "created_by": task["created_by"],
        "created_at": task["created_at"],
    }


def comment_response(comment):
    return {
        "id": comment["id"],
        "task_id": comment["task_id"],
        "user_id": comment["user_id"],
        "username": comment["username"],
        "body": comment["body"],
        "created_at": comment["created_at"],
    }


class UserRepository:
    def __init__(self, connection):
        self.connection = connection

    def list_users(self):
        return self.connection.execute(
            "SELECT id, username, email, created_at FROM users"
        ).fetchall()

    def find_by_email(self, email: str):
        return self.connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,),
        ).fetchone()

    def find_public_by_id(self, user_id: int):
        return self.connection.execute(
            "SELECT id, username, email FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()

    def create(self, username: str, email: str, password_hash: str):
        try:
            cursor = self.connection.execute(
                """
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (username, email, password_hash),
            )
        except IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists",
            )

        return self.find_public_by_id(cursor.lastrowid)


class AuthRepository:
    def __init__(self, connection):
        self.connection = connection

    def create_token(self, token: str, user_id: int):
        self.connection.execute(
            "INSERT INTO auth_tokens (token, user_id) VALUES (?, ?)",
            (token, user_id),
        )

    def get_user_by_token(self, token: str):
        return self.connection.execute(
            """
            SELECT users.id, users.username, users.email
            FROM auth_tokens
            JOIN users ON users.id = auth_tokens.user_id
            WHERE auth_tokens.token = ?
            """,
            (token,),
        ).fetchone()


class ProjectRepository:
    def __init__(self, connection):
        self.connection = connection

    def list_for_user(self, user_id: int):
        return self.connection.execute(
            """
            SELECT id, title, description, tech, owner_id, created_at
            FROM projects
            WHERE id IN (
                SELECT project_id
                FROM project_members
                WHERE user_id = ?
            )
            ORDER BY created_at DESC
            """,
            (user_id,),
        ).fetchall()

    def create(self, title: str, description: str, tech: str, owner_id: int):
        cursor = self.connection.execute(
            """
            INSERT INTO projects (title, description, tech, owner_id)
            VALUES (?, ?, ?, ?)
            """,
            (title, description, tech, owner_id),
        )
        project_id = cursor.lastrowid

        self.connection.execute(
            """
            INSERT INTO project_members (project_id, user_id, role)
            VALUES (?, ?, 'owner')
            """,
            (project_id, owner_id),
        )

        return self.find_by_id(project_id)

    def find_by_id(self, project_id: int):
        return self.connection.execute(
            """
            SELECT id, title, description, tech, owner_id, created_at
            FROM projects
            WHERE id = ?
            """,
            (project_id,),
        ).fetchone()


class MemberRepository:
    def __init__(self, connection):
        self.connection = connection

    def get_membership(self, project_id: int, user_id: int):
        return self.connection.execute(
            """
            SELECT id, project_id, user_id, role
            FROM project_members
            WHERE project_id = ? AND user_id = ?
            """,
            (project_id, user_id),
        ).fetchone()

    def list_for_project(self, project_id: int):
        return self.connection.execute(
            """
            SELECT project_members.id, project_members.project_id,
                   project_members.user_id, users.username, users.email,
                   project_members.role, project_members.created_at
            FROM project_members
            JOIN users ON users.id = project_members.user_id
            WHERE project_members.project_id = ?
            ORDER BY project_members.created_at ASC
            """,
            (project_id,),
        ).fetchall()

    def add_member(self, project_id: int, user_id: int, role: str):
        try:
            cursor = self.connection.execute(
                """
                INSERT INTO project_members (project_id, user_id, role)
                VALUES (?, ?, ?)
                """,
                (project_id, user_id, role),
            )
        except IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User is already a member of this project",
            )

        return self.find_by_member_id(cursor.lastrowid)

    def find_by_member_id(self, member_id: int):
        return self.connection.execute(
            """
            SELECT project_members.id, project_members.project_id,
                   project_members.user_id, users.username, users.email,
                   project_members.role, project_members.created_at
            FROM project_members
            JOIN users ON users.id = project_members.user_id
            WHERE project_members.id = ?
            """,
            (member_id,),
        ).fetchone()

    def update_role(self, project_id: int, user_id: int, role: str):
        cursor = self.connection.execute(
            """
            UPDATE project_members
            SET role = ?
            WHERE project_id = ? AND user_id = ?
            """,
            (role, project_id, user_id),
        )
        return cursor.rowcount


class TaskRepository:
    def __init__(self, connection):
        self.connection = connection

    def list_for_project(self, project_id: int):
        return self.connection.execute(
            """
            SELECT id, project_id, title, description, status,
                   assigned_to, created_by, created_at
            FROM tasks
            WHERE project_id = ?
            ORDER BY created_at DESC
            """,
            (project_id,),
        ).fetchall()

    def find_by_id(self, task_id: int):
        return self.connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

    def create(self, project_id: int, title: str, description: str, assigned_to, created_by: int):
        cursor = self.connection.execute(
            """
            INSERT INTO tasks (
                project_id, title, description, assigned_to, created_by
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (project_id, title, description, assigned_to, created_by),
        )
        return self.find_by_id(cursor.lastrowid)

    def update(self, task_id: int, title: str, description: str, task_status: str, assigned_to):
        self.connection.execute(
            """
            UPDATE tasks
            SET title = ?, description = ?, status = ?, assigned_to = ?
            WHERE id = ?
            """,
            (title, description, task_status, assigned_to, task_id),
        )
        return self.find_by_id(task_id)


class CommentRepository:
    def __init__(self, connection):
        self.connection = connection

    def get_task_for_member(self, task_id: int, user_id: int):
        return self.connection.execute(
            """
            SELECT tasks.*
            FROM tasks
            JOIN project_members
              ON project_members.project_id = tasks.project_id
            WHERE tasks.id = ? AND project_members.user_id = ?
            """,
            (task_id, user_id),
        ).fetchone()

    def list_for_task(self, task_id: int):
        return self.connection.execute(
            """
            SELECT task_comments.id, task_comments.task_id,
                   task_comments.user_id, users.username,
                   task_comments.body, task_comments.created_at
            FROM task_comments
            JOIN users ON users.id = task_comments.user_id
            WHERE task_comments.task_id = ?
            ORDER BY task_comments.created_at ASC
            """,
            (task_id,),
        ).fetchall()

    def create(self, task_id: int, user_id: int, body: str):
        cursor = self.connection.execute(
            """
            INSERT INTO task_comments (task_id, user_id, body)
            VALUES (?, ?, ?)
            """,
            (task_id, user_id, body),
        )

        return self.find_by_id(cursor.lastrowid)

    def find_by_id(self, comment_id: int):
        return self.connection.execute(
            """
            SELECT task_comments.id, task_comments.task_id,
                   task_comments.user_id, users.username,
                   task_comments.body, task_comments.created_at
            FROM task_comments
            JOIN users ON users.id = task_comments.user_id
            WHERE task_comments.id = ?
            """,
            (comment_id,),
        ).fetchone()
