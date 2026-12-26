import argparse
import getpass
import os
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.security import hash_password
from app.repositories.csv_repository import CSVRepository


def _environment() -> str:
    return os.getenv("APP_ENV", "").strip().lower()


def _assert_development_environment():
    environment = _environment()
    if not environment:
        raise ValueError("APP_ENV must be set to development or local.")
    if environment in {"prod", "production", "live"}:
        raise ValueError("Refusing to provision a development admin in production.")
    if environment not in {"dev", "development", "local", "test"}:
        raise ValueError(f"Refusing to provision admin for unsupported APP_ENV={environment!r}.")


def provision_dev_admin(email: str | None = None, password: str | None = None) -> dict:
    _assert_development_environment()

    admin_email = (email or os.getenv("DATINGAPP_ADMIN_EMAIL", "")).strip().lower()
    if not admin_email:
        raise ValueError("Set DATINGAPP_ADMIN_EMAIL or pass --email.")

    admin_password = password or os.getenv("DATINGAPP_ADMIN_PASSWORD")
    if not admin_password:
        admin_password = getpass.getpass("Development admin password: ")

    if len(admin_password) < 12:
        raise ValueError("Development admin password must be at least 12 characters.")

    repository = CSVRepository()
    existing = repository.get_user_by_email(admin_email)
    if existing:
        if existing.get("role") != "admin":
            raise ValueError("A non-admin user already exists for that email.")
        return {"status": "exists", "id": existing["id"], "email": existing["email"], "role": existing["role"]}

    created = repository.create_user(
        email=admin_email,
        password_hash=hash_password(admin_password),
        role="admin",
        is_test_data=True,
    )
    return {"status": "created", "id": created["id"], "email": created["email"], "role": created["role"]}


def main() -> int:
    parser = argparse.ArgumentParser(description="Provision a local development-only admin account.")
    parser.add_argument("--email", help="Admin email. Defaults to DATINGAPP_ADMIN_EMAIL.")
    args = parser.parse_args()

    try:
        result = provision_dev_admin(email=args.email)
    except ValueError as exc:
        print(f"Admin provisioning aborted: {exc}", file=sys.stderr)
        return 1

    print(f"Admin {result['status']}: {result['email']} ({result['id']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
