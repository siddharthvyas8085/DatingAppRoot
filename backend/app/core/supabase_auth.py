import os

from dotenv import load_dotenv
from supabase import create_client
from supabase_auth.errors import AuthApiError, AuthRetryableError, AuthWeakPasswordError

from app.core.supabase_config import get_supabase_auth_key, get_supabase_url


load_dotenv()


def is_supabase_auth_enabled() -> bool:
    value = os.getenv("USE_SUPABASE", "false").strip().lower()
    return value in {"1", "true", "yes", "on"}


def get_supabase_client():
    url = get_supabase_url()
    key = get_supabase_auth_key()

    if not url or not key:
        raise ValueError("Supabase Auth is enabled but SUPABASE_URL/SUPABASE_PUBLISHABLE_KEY are missing")

    return create_client(url, key)


def sign_up_with_supabase(email: str, password: str):
    client = get_supabase_client()
    try:
        response = client.auth.sign_up({
            "email": email,
            "password": password,
        })
    except AuthRetryableError as error:
        raise RuntimeError("Supabase Auth is temporarily unavailable") from error
    except AuthWeakPasswordError as error:
        raise ValueError("Password does not meet the Supabase password requirements") from error
    except AuthApiError as error:
        message = str(error).lower()
        if "already registered" in message or "already exists" in message:
            raise ValueError("Email already registered") from error
        raise ValueError("Registration could not be completed") from error
    except Exception as error:
        raise RuntimeError("Supabase Auth is temporarily unavailable") from error

    user = getattr(response, "user", None)
    if user is None and hasattr(response, "get"):
        user = response.get("user")

    if user is None:
        raise ValueError("Supabase signup failed")

    confirmed_at = getattr(user, "email_confirmed_at", None) or getattr(user, "confirmed_at", None)
    return {
        "id": user.id,
        "email": user.email,
        "message": (
            "Registration successful. You can log in now."
            if confirmed_at
            else "Account created. Check your email and confirm your address before logging in."
        ),
    }


def sign_in_with_supabase(email: str, password: str):
    client = get_supabase_client()
    try:
        response = client.auth.sign_in_with_password({
            "email": email,
            "password": password,
        })
    except AuthRetryableError as error:
        raise RuntimeError("Supabase Auth is temporarily unavailable") from error
    except AuthApiError as error:
        raise ValueError("Invalid email or password") from error
    except Exception as error:
        raise RuntimeError("Supabase Auth is temporarily unavailable") from error

    session = getattr(response, "session", None)
    user = getattr(response, "user", None)

    if session is None and hasattr(response, "get"):
        session = response.get("session")

    if user is None and hasattr(response, "get"):
        user = response.get("user")

    if session is None or user is None:
        raise ValueError("Invalid email or password")

    return {
        "id": user.id,
        "email": user.email,
        "access_token": session.access_token,
        "refresh_token": session.refresh_token,
    }


def refresh_supabase_session(refresh_token: str):
    if not refresh_token:
        raise ValueError("Refresh token is required")

    try:
        response = get_supabase_client().auth.refresh_session(refresh_token)
    except AuthRetryableError as error:
        raise RuntimeError("Supabase Auth is temporarily unavailable") from error
    except AuthApiError as error:
        raise ValueError("Session refresh failed") from error
    except Exception as error:
        raise RuntimeError("Supabase Auth is temporarily unavailable") from error
    session = getattr(response, "session", None)
    user = getattr(response, "user", None)

    if session is None or user is None:
        raise ValueError("Session refresh failed")

    return {
        "id": user.id,
        "email": user.email,
        "access_token": session.access_token,
        "refresh_token": session.refresh_token,
    }


def get_user_from_supabase_token(access_token: str):
    try:
        client = get_supabase_client()
        response = client.auth.get_user(access_token)
    except AuthRetryableError as error:
        raise RuntimeError("Supabase Auth is temporarily unavailable") from error
    except AuthApiError as error:
        raise ValueError("Invalid authentication token") from error
    except Exception as error:
        raise RuntimeError("Supabase Auth is temporarily unavailable") from error

    user = getattr(response, "user", None)
    if user is None and hasattr(response, "get"):
        user = response.get("user")

    if user is None:
        raise ValueError("User not found")

    return {
        "id": user.id,
        "email": user.email,
    }
