from fastapi import FastAPI
from app.database import init_db
from app.routes.users import router as user_router
from app.routes.projects import router as project_router
from app.routes.auth import router as auth_router
from app.routes.members import router as member_router
from app.routes.tasks import router as task_router
from app.routes.comments import router as comment_router

app = FastAPI(title="DevCollab Beginner API")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/")
def home():
    return {"message": "Welcome to DevCollab Platform"}


app.include_router(user_router)
app.include_router(project_router)
app.include_router(auth_router)
app.include_router(member_router)
app.include_router(task_router)
app.include_router(comment_router)
