from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.settings import settings
from backend.routers import health, upload, export_router, import_router, settings_router

app = FastAPI(title="AI MindMap", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.CORS_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(upload.router)
app.include_router(export_router.router)
app.include_router(import_router.router)
app.include_router(settings_router.router)
