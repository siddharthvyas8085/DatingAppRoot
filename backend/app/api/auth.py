# from fastapi import APIRouter, HTTPException, status
from fastapi import APIRouter, Depends, HTTPException, status
from app.core.dependencies import get_current_user

from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RefreshRequest,
    RegisterRequest,
    RegisterResponse,
)

from app.services.auth_service import auth_service
from app.core.supabase_auth import is_supabase_auth_enabled, refresh_supabase_session


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(request: RegisterRequest):

    try:

        user = auth_service.register_user(
            email=request.email,
            password=request.password,
        )

        return RegisterResponse(
            id=user["id"],
            email=user["email"],
            message=user.get("message", "Registration successful. You can log in now."),
        )

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is temporarily unavailable.",
        ) from error


@router.post(
    "/login",
    response_model=LoginResponse,
)
def login(request: LoginRequest):

    try:

        result = auth_service.login_user(
            email=request.email,
            password=request.password,
        )

        return LoginResponse(
            id=result["id"],
            email=result["email"],
            access_token=result["access_token"],
            refresh_token=result.get("refresh_token"),
        )

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
        )
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is temporarily unavailable.",
        ) from error


@router.post("/refresh", response_model=LoginResponse)
def refresh_session(request: RefreshRequest):
    if not is_supabase_auth_enabled():
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Session refresh is available when Supabase Auth is enabled.",
        )

    try:
        result = refresh_supabase_session(request.refresh_token)
        return LoginResponse(
            id=result["id"],
            email=result["email"],
            access_token=result["access_token"],
            refresh_token=result["refresh_token"],
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired. Please log in again.",
        ) from error
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is temporarily unavailable.",
        ) from error


@router.get("/me")
def get_me(
    current_user: dict = Depends(get_current_user),
):
    return {
        "id": current_user["id"],
        "email": current_user["email"],
    }
