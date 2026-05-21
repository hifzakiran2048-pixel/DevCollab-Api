from fastapi import APIRouter, Depends, HTTPException, status

from app.auth_utils import get_current_user
from app.database import get_connection
from app.repositories import CommentRepository, comment_response
from app.schemas import CommentCreate

router = APIRouter()


def get_task_for_member(connection, task_id: int, user_id: int):
    task = CommentRepository(connection).get_task_for_member(task_id, user_id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    return task


@router.get("/tasks/{task_id}/comments")
def get_task_comments(
    task_id: int,
    current_user=Depends(get_current_user),
):
    with get_connection() as connection:
        comments = CommentRepository(connection)
        get_task_for_member(connection, task_id, current_user["id"])

        task_comments = comments.list_for_task(task_id)

    return {"comments": [comment_response(comment) for comment in task_comments]}


@router.post("/tasks/{task_id}/comments")
def create_task_comment(
    task_id: int,
    comment: CommentCreate,
    current_user=Depends(get_current_user),
):
    with get_connection() as connection:
        comments = CommentRepository(connection)
        get_task_for_member(connection, task_id, current_user["id"])

        saved_comment = comments.create(task_id, current_user["id"], comment.body)

    return {
        "message": "Comment added successfully",
        "comment": comment_response(saved_comment),
    }
