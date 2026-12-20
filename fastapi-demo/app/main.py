from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.routers import tasks, health, stats

from app.core.exceptions import (
    TaskNotFoundError,
    TaskConflictError,
    TaskValidationError
)
from app.core.config import settings

from app.core.logging import configure_logging

#  Docker cache experiment for testing

configure_logging()

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
)

@app.exception_handler(TaskNotFoundError)
async def handle_task_not_found(
    request: Request,
    exc: TaskNotFoundError
):
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)}
    )


@app.exception_handler(TaskConflictError)
async def handle_task_conflict(
    request: Request,
    exc: TaskConflictError
):
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)}
    )


@app.exception_handler(TaskValidationError)
async def handle_task_validation(
    request: Request,
    exc: TaskValidationError
):
    return JSONResponse(
        status_code=422,
        content={"detail": str(exc)}
    )


app.include_router(health.router)
app.include_router(tasks.router)
app.include_router(stats.router)