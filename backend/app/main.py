from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app.utils.file_utils import create_upload_directories

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)


@app.on_event("startup")
async def startup_event():
    create_upload_directories()


app.include_router(api_router)


@app.get("/")
def root():
    return {
        "message": "AI Exercise Form Analysis System API",
        "version": settings.APP_VERSION,
    }