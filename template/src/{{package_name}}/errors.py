"""Errors that services raise, and how they become HTTP responses."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AppError(Exception):
    status_code = 400


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409


async def handle_app_error(_request: Request, error: Exception) -> JSONResponse:
    status_code = error.status_code if isinstance(error, AppError) else 500
    return JSONResponse({"detail": str(error)}, status_code=status_code)


def install(app: FastAPI) -> None:
    app.add_exception_handler(AppError, handle_app_error)
