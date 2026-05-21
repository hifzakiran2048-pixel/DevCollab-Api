import hashlib
import hmac
import secrets

from fastapi import APIRouter, HTTPException, status

from app.database import get_connection
from app.repositories import AuthRepository, UserRepository, user_response
from app.schemas import LoginData, RegisterData

router = APIRouter()


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ).hex()

    return f"{salt}:{password_hash}"


def verify_password(password: str, stored_password: str) -> bool:
    salt, stored_hash = stored_password.split(":", 1)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ).hex()

    return hmac.compare_digest(password_hash, stored_hash)


@router.post("/login")
def login(data: LoginData):
    with get_connection() as connection:
        users = UserRepository(connection)
        auth = AuthRepository(connection)
        user = users.find_by_email(data.email)

        if not user or not verify_password(data.password, user["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        access_token = secrets.token_urlsafe(32)
        auth.create_token(access_token, user["id"])

    return {
        "message": "Login successful",
        "access_token": access_token,
        "user": user_response(user),
    }


@router.post("/register")
def register(data: RegisterData):
    with get_connection() as connection:
        user = UserRepository(connection).create(
            data.username,
            data.email,
            hash_password(data.password),
        )

    return {
        "message": "User registered successfully",
        "user": user_response(user),
    }
