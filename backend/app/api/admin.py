import os

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import require_admin
from app.repositories.factory import get_repository


router = APIRouter(prefix="/admin", tags=["Admin"])
repository = get_repository()


def _sanitize_user(user: dict) -> dict:
    return {
        "id": user.get("id"),
        "email": user.get("email"),
        "role": user.get("role", "user"),
        "is_test_data": user.get("is_test_data", "false"),
        "created_at": user.get("created_at"),
    }


@router.get("/health")
def admin_health(current_user: dict = Depends(require_admin)):
    if os.getenv("APP_ENV", "development").strip().lower() in {"prod", "production", "live"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin routes are disabled in production.",
        )
    return {
        "status": "ok",
        "role": current_user.get("role", "admin"),
        "user_id": current_user["id"],
        "environment": os.getenv("APP_ENV", "development"),
    }


@router.get("/users")
def list_admin_users(current_user: dict = Depends(require_admin)):
    if os.getenv("APP_ENV", "development").strip().lower() in {"prod", "production", "live"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin routes are disabled in production.",
        )

    users = repository.get_all_users()
    return {
        "count": len(users),
        "users": [_sanitize_user(user) for user in users],
        "requested_by": current_user["id"],
    }
