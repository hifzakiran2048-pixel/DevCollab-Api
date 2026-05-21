from fastapi import APIRouter

from app.database import get_connection
from app.repositories import UserRepository
from app.schemas import UserCreate

router = APIRouter()


@router.get("/users")
def get_users():
    with get_connection() as connection:
        users = UserRepository(connection).list_users()

    return {"users": [dict(user) for user in users]}


@router.post("/users")
def create_user(user: UserCreate):
    return {
        "message": "Use /register to create users with passwords",
        "user": user,
    }
