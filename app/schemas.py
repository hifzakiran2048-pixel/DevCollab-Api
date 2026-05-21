from pydantic import BaseModel


class RegisterData(BaseModel):
    username: str
    email: str
    password: str


class LoginData(BaseModel):
    email: str
    password: str


class UserCreate(BaseModel):
    username: str
    email: str


class ProjectCreate(BaseModel):
    title: str
    description: str = ""
    tech: str


class MemberInvite(BaseModel):
    email: str
    role: str = "member"


class MemberRoleUpdate(BaseModel):
    role: str


class TaskCreate(BaseModel):
    title: str
    description: str = ""
    assigned_to: int | None = None


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None
    assigned_to: int | None = None


class CommentCreate(BaseModel):
    body: str
