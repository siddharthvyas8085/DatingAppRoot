import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from jose import jwt
from passlib.context import CryptContext


load_dotenv()


pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
)


def get_jwt_secret_key(app_env: str, configured_secret: str | None) -> str:
    if app_env.strip().lower() in {"prod", "production", "live"}:
        configured_secret = configured_secret or ""
        if (
            len(configured_secret) < 32
            or configured_secret == "change-this-to-a-random-secret-key"
            or configured_secret == "development-secret-key"
        ):
            raise RuntimeError(
                "Production requires an explicitly configured JWT_SECRET_KEY "
                "containing at least 32 characters."
            )
        return configured_secret

    return configured_secret or "development-secret-key"


JWT_SECRET_KEY = get_jwt_secret_key(
    os.getenv("APP_ENV", "development"),
    os.getenv("JWT_SECRET_KEY"),
)

JWT_ALGORITHM = os.getenv(
    "JWT_ALGORITHM",
    "HS256",
)

JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv(
        "JWT_ACCESS_TOKEN_EXPIRE_MINUTES",
        "60",
    )
)


def hash_password(password: str) -> str:
    normalized = password.encode("utf-8")[:72].decode("utf-8", errors="ignore")
    return pwd_context.hash(normalized)


def verify_password(
    plain_password: str,
    password_hash: str,
) -> bool:

    return pwd_context.verify(
        plain_password,
        password_hash,
    )


def create_access_token(user_id: str) -> str:

    expire = datetime.now(
        timezone.utc
    ) + timedelta(
        minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": user_id,
        "exp": expire,
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )