from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.router import api_router
from app.core.config import settings
from app.utils.file_utils import create_upload_directories
print("🔥 MY MAIN.PY IS RUNNING")
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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