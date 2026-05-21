from fastapi import APIRouter, Depends, HTTPException, status

from app.auth_utils import get_current_user, get_project_membership
from app.database import get_connection
from app.repositories import (
    MemberRepository,
    TaskRepository,
    VALID_STATUSES,
    task_response,
)
from app.schemas import TaskCreate, TaskUpdate

router = APIRouter()


def ensure_project_member(connection, project_id: int, user_id: int):
    member = MemberRepository(connection).get_membership(project_id, user_id)

    if not member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Assigned user must be a project member",
        )


@router.get("/projects/{project_id}/tasks")
def get_project_tasks(
    project_id: int,
    membership=Depends(get_project_membership),
):
    with get_connection() as connection:
        tasks = TaskRepository(connection).list_for_project(project_id)

    return {"tasks": [task_response(task) for task in tasks]}


@router.post("/projects/{project_id}/tasks")
def create_project_task(
    project_id: int,
    task: TaskCreate,
    current_user=Depends(get_current_user),
    membership=Depends(get_project_membership),
):
    with get_connection() as connection:
        tasks = TaskRepository(connection)

        if task.assigned_to is not None:
            ensure_project_member(connection, project_id, task.assigned_to)

        saved_task = tasks.create(
            project_id,
            task.title,
            task.description,
            task.assigned_to,
            current_user["id"],
        )

    return {
        "message": "Task created successfully",
        "task": task_response(saved_task),
    }


@router.patch("/tasks/{task_id}")
def update_task(
    task_id: int,
    data: TaskUpdate,
    current_user=Depends(get_current_user),
):
    with get_connection() as connection:
        tasks = TaskRepository(connection)
        task = tasks.find_by_id(task_id)

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found",
            )

        ensure_project_member(connection, task["project_id"], current_user["id"])

        if data.status is not None and data.status not in VALID_STATUSES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Status must be todo, in_progress, review, or done",
            )

        if data.assigned_to is not None:
            ensure_project_member(connection, task["project_id"], data.assigned_to)

        updated = {
            "title": data.title if data.title is not None else task["title"],
            "description": (
                data.description
                if data.description is not None
                else task["description"]
            ),
            "status": data.status if data.status is not None else task["status"],
            "assigned_to": (
                data.assigned_to
                if data.assigned_to is not None
                else task["assigned_to"]
            ),
        }

        saved_task = tasks.update(
            task_id,
            updated["title"],
            updated["description"],
            updated["status"],
            updated["assigned_to"],
        )

    return {
        "message": "Task updated successfully",
        "task": task_response(saved_task),
    }
