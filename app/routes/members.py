from fastapi import APIRouter, Depends, HTTPException, status

from app.auth_utils import get_project_membership, require_project_admin
from app.database import get_connection
from app.repositories import (
    EDITABLE_ROLES,
    MemberRepository,
    ProjectRepository,
    UserRepository,
    member_response,
)
from app.schemas import MemberInvite, MemberRoleUpdate

router = APIRouter()


@router.get("/projects/{project_id}/members")
def get_project_members(
    project_id: int,
    membership=Depends(get_project_membership),
):
    with get_connection() as connection:
        members = MemberRepository(connection).list_for_project(project_id)

    return {"members": [member_response(member) for member in members]}


@router.post("/projects/{project_id}/members")
def invite_project_member(
    project_id: int,
    invite: MemberInvite,
    membership=Depends(require_project_admin),
):
    if invite.role not in EDITABLE_ROLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role must be admin, member, or viewer",
        )

    with get_connection() as connection:
        users = UserRepository(connection)
        members = MemberRepository(connection)
        user = users.find_by_email(invite.email)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No user exists with this email",
            )

        member = members.add_member(project_id, user["id"], invite.role)

    return {
        "message": "Project member added successfully",
        "member": member_response(member),
    }


@router.patch("/projects/{project_id}/members/{user_id}")
def update_project_member_role(
    project_id: int,
    user_id: int,
    data: MemberRoleUpdate,
    membership=Depends(require_project_admin),
):
    if data.role not in EDITABLE_ROLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role must be admin, member, or viewer",
        )

    with get_connection() as connection:
        projects = ProjectRepository(connection)
        members = MemberRepository(connection)
        project = projects.find_by_id(project_id)

        if project and project["owner_id"] == user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Project owner role cannot be changed",
            )

        if members.update_role(project_id, user_id, data.role) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project member not found",
            )

    return {"message": "Member role updated successfully"}
