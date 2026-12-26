import logging
import os
import time
import uuid
from collections import defaultdict, deque
from threading import Lock

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.api.admin import router as admin_router
from app.api.ai import router as ai_router
from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.api.matches import router as matches_router
from app.api.preferences import router as preferences_router
from app.api.profile import router as profile_router
from app.api.safety import router as safety_router
from app.repositories.factory import get_repository


request_logger = logging.getLogger("datingapp.requests")

RATE_LIMIT_WINDOW_SECONDS = 60
RATE_LIMIT_MAX_REQUESTS = 10
RATE_LIMIT_PATHS = (
    "/auth/register",
    "/auth/login",
    "/auth/refresh",
    "/safety/block",
    "/safety/report",
    "/safety/unmatch",
)
rate_limit_requests: dict[str, deque[float]] = defaultdict(deque)
rate_limit_lock = Lock()


def get_cors_origins() -> list[str]:
    app_env = os.getenv("APP_ENV", "development").strip().lower()
    configured_origins = os.getenv("CORS_ALLOWED_ORIGINS", "")
    origins = [origin.strip() for origin in configured_origins.split(",") if origin.strip()]

    if origins:
        if "*" in origins:
            raise RuntimeError("CORS_ALLOWED_ORIGINS must not contain '*'.")
        return origins

    if app_env in {"prod", "production", "live"}:
        raise RuntimeError(
            "Production requires CORS_ALLOWED_ORIGINS to contain an explicit "
            "comma-separated allowlist."
        )

    return [
        "http://localhost:8081",
        "http://127.0.0.1:8081",
        "http://localhost:19006",
        "http://127.0.0.1:19006",
    ]


app = FastAPI(
    title="Dating App API",
    description="Backend API for the dating application",
    version="0.1.0",
)

@app.middleware("http")
async def apply_beta_safeguards(request: Request, call_next: RequestResponseEndpoint):
    if request.method == "POST" and request.url.path in RATE_LIMIT_PATHS:
        client_ip = request.client.host if request.client else "unknown"
        now = time.monotonic()

        with rate_limit_lock:
            timestamps = rate_limit_requests[client_ip]
            while timestamps and now - timestamps[0] >= RATE_LIMIT_WINDOW_SECONDS:
                timestamps.popleft()

            if len(timestamps) >= RATE_LIMIT_MAX_REQUESTS:
                response = JSONResponse(
                    status_code=429,
                    content={"detail": "Too many requests. Please try again later."},
                )
                response.headers["Retry-After"] = str(RATE_LIMIT_WINDOW_SECONDS)
                return response

            timestamps.append(now)

    return await call_next(request)

@app.middleware("http")
async def add_request_id(request: Request, call_next: RequestResponseEndpoint):
    request_id = uuid.uuid4().hex
    request.state.request_id = request_id
    started_at = time.perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-Frame-Options"] = "DENY"
        return response
    finally:
        request_logger.info(
            "request completed",
            extra={
                "request_id": request_id,
                "http_method": request.method,
                "status_code": status_code,
                "duration_ms": round((time.perf_counter() - started_at) * 1000, 2),
            },
        )


app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


app.include_router(admin_router)
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(preferences_router)
app.include_router(matches_router)
app.include_router(chat_router)
app.include_router(ai_router)
app.include_router(safety_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/health/ready")
def readiness_check():
    try:
        repository = get_repository()
        health_check_method = getattr(repository, "health_check", None)
        if health_check_method:
            health_check_method()
        return {"status": "ready"}
    except Exception as error:
        request_logger.exception("readiness check failed")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Backend dependencies are unavailable",
        ) from error
