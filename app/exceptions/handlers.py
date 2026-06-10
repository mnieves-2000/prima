import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions.errors import AWSServiceError, UserAlreadyExistsError, UserNotFoundError

log = structlog.get_logger()


def register_handlers(app: FastAPI) -> None:
    @app.exception_handler(UserNotFoundError)
    async def user_not_found(request: Request, exc: UserNotFoundError) -> JSONResponse:
        log.warning("user_not_found", user_id=exc.user_id, path=request.url.path)
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(UserAlreadyExistsError)
    async def user_conflict(request: Request, exc: UserAlreadyExistsError) -> JSONResponse:
        log.warning("user_already_exists", email=exc.email, path=request.url.path)
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(AWSServiceError)
    async def aws_error(request: Request, exc: AWSServiceError) -> JSONResponse:
        log.error(
            "aws_service_error",
            service=exc.service,
            operation=exc.operation,
            error=str(exc.original),
        )
        return JSONResponse(
            status_code=503,
            content={"detail": "Upstream service temporarily unavailable"},
        )
