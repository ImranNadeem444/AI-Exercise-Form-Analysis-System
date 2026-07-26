from fastapi import APIRouter

from app.api.routes import auth
from app.api.routes import profile
from app.api.routes.exercise_sessions import router as exercise_session_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes import reports
from app.api.routes import upload
from app.api.routes import exercises

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(profile.router)
api_router.include_router(exercise_session_router)
api_router.include_router(dashboard_router)
api_router.include_router(reports.router)
api_router.include_router(upload.router)
api_router.include_router(exercises.router)