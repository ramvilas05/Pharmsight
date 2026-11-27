from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


def error_payload(
    *,
    correlation_id: str,
    code: str,
    message: str,
) -> dict:
    return {
        "error": {
            "code": code,
            "message": message,
            "correlation_id": correlation_id,
        }
    }


def get_correlation_id(request: Request) -> str:
    return getattr(request.state, "correlation_id", "unavailable")


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    detail = exc.detail
    if isinstance(detail, dict):
        message = str(detail.get("message") or detail)
    else:
        message = str(detail)
    return JSONResponse(
        status_code=exc.status_code,
        headers={
            "X-Correlation-ID": get_correlation_id(request),
        },
        content=error_payload(
            correlation_id=get_correlation_id(request),
            code=f"HTTP_{exc.status_code}",
            message=message,
        ),
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        headers={
            "X-Correlation-ID": get_correlation_id(request),
        },
        content=error_payload(
            correlation_id=get_correlation_id(request),
            code="VALIDATION_ERROR",
            message="The request payload is invalid",
        ),
    )


async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    from app.core.observability import log_event

    log_event(
        "request.unhandled_error",
        correlation_id=get_correlation_id(request),
        method=request.method,
        path=request.url.path,
        error_type=type(exc).__name__,
    )
    return JSONResponse(
        status_code=500,
        headers={
            "X-Correlation-ID": get_correlation_id(request),
        },
        content=error_payload(
            correlation_id=get_correlation_id(request),
            code="INTERNAL_ERROR",
            message="An unexpected internal error occurred",
        ),
    )
