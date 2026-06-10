from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI

from app.api.v1.router import router as v1_router
from app.config import settings
from app.exceptions.handlers import register_handlers
from app.logging_config import configure_structlog

log = structlog.get_logger()

# comment
@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_structlog(settings.log_level)
    log.info("startup", service="user-service", log_level=settings.log_level)
    yield
    log.info("shutdown", service="user-service")


app = FastAPI(
    title="User Service",
    version="0.1.0",
    description="User management API backed by DynamoDB and S3",
    lifespan=lifespan,
)

register_handlers(app)
app.include_router(v1_router, prefix="/v1")
