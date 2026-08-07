from fastapi import APIRouter

from app.api.routes import auth
from app.api.routes import profile
from app.api.routes import upload
from app.api.routes import exercises
from app.api.routes import reports
from app.api.routes import live_feedback

from app.api.routes.dashboard import (
    router as dashboard_router,
)

from app.api.routes.exercise_sessions import (
    router as exercise_session_router,
)


api_router = APIRouter()


# Authentication
api_router.include_router(
    auth.router
)

# Profile
api_router.include_router(
    profile.router
)

# Exercise sessions
api_router.include_router(
    exercise_session_router
)

# Dashboard
api_router.include_router(
    dashboard_router
)

# Reports
api_router.include_router(
    reports.router
)

# Uploads
api_router.include_router(
    upload.router
)

# Exercises
api_router.include_router(
    exercises.router
)

# Live AI WebSocket
api_router.include_router(
    live_feedback.router
)