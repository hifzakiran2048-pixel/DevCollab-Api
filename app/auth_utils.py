from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.database import get_connection
from app.repositories import AuthRepository, MemberRepository

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
):
    token = credentials.credentials
    with get_connection() as connection:
        user = AuthRepository(connection).get_user_by_token(token)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    return user


def get_project_membership(project_id: int, current_user=Depends(get_current_user)):
    with get_connection() as connection:
        membership = MemberRepository(connection).get_membership(
            project_id,
            current_user["id"],
        )

    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this project",
        )

    return membership


def require_project_admin(project_id: int, current_user=Depends(get_current_user)):
    membership = get_project_membership(project_id, current_user)

    if membership["role"] not in {"owner", "admin"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project owners and admins can do this",
        )

    return membership
