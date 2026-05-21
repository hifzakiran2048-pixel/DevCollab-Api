from fastapi import APIRouter, Depends

from app.auth_utils import get_current_user
from app.database import get_connection
from app.repositories import ProjectRepository, project_response
from app.schemas import ProjectCreate

router = APIRouter()


@router.get("/projects")
def get_projects(current_user=Depends(get_current_user)):
    with get_connection() as connection:
        projects = ProjectRepository(connection).list_for_user(current_user["id"])

    return {"projects": [project_response(project) for project in projects]}


@router.post("/projects")
def create_project(project: ProjectCreate, current_user=Depends(get_current_user)):
    with get_connection() as connection:
        saved_project = ProjectRepository(connection).create(
            project.title,
            project.description,
            project.tech,
            current_user["id"],
        )

    return {
        "message": "Project created successfully",
        "project": project_response(saved_project),
    }
