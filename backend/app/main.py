from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.v1.auth import router as auth_router
from app.api.v1.incidents import router as incidents_router
from app.api.v1.users import router as users_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Engineering Operations Intelligence Platform",
    version="0.1.0",
)

app.include_router(health_router)
app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(incidents_router, prefix="/api/v1")

from app.api.v1.deployments import router as deployments_router  # noqa: E402
app.include_router(deployments_router, prefix="/api/v1")

from app.api.v1.metrics import router as metrics_router  # noqa: E402
app.include_router(metrics_router, prefix="/api/v1")
