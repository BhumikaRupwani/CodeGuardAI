from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.analysis import router as analysis_router
from backend.app.api.health import router as health_router
from backend.app.core.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AI-powered software quality, automated code review, "
        "security analysis and developer intelligence platform."
    ),
    debug=settings.DEBUG,
    docs_url="/docs",
    redoc_url="/redoc",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix=settings.API_PREFIX)


@app.get("/", tags=["System"])
def root():
    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "Welcome to CodeGuard AI",
        "status": "running",
        "documentation": "/docs",
        "health": f"{settings.API_PREFIX}/health",
    }


app.include_router(analysis_router, prefix=settings.API_PREFIX)


from backend.app.api.assistant import router as assistant_router

app.include_router(assistant_router, prefix="/api/v1")


from backend.app.api.repository import router as repository_router

app.include_router(repository_router, prefix="/api/v1")


from backend.app.api.dependencies import router as dependencies_router

app.include_router(
    dependencies_router,
    prefix="/api/v1"
)
