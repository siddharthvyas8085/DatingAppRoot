import argparse
import csv
import shutil
import sys
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

sys.path.insert(0, str(BASE_DIR))
from app.core.supabase_config import get_supabase_key, get_supabase_url

load_dotenv(BASE_DIR / ".env")


def read_users() -> list[dict]:
    path = DATA_DIR / "users.csv"
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args()

    url = get_supabase_url()
    key = get_supabase_key()
    if not url or not key:
        raise SystemExit("Supabase URL/key are not configured")

    client = create_client(url, key)
    csv_users = read_users()

    existing_users = client.auth.admin.list_users()
    existing = getattr(existing_users, "users", [])
    existing_ids = {str(getattr(user, "id", "")) for user in existing}
    existing_emails = {
        str(getattr(user, "email", "")).lower()
        for user in existing
    }

    missing = [
        user for user in csv_users
        if user["id"] not in existing_ids
        and user["email"].lower() not in existing_emails
    ]

    print(f"CSV users: {len(csv_users)}")
    print(f"Existing Supabase auth users: {len(existing)}")
    print(f"Missing auth users: {len(missing)}")

    if not args.apply:
        print("Dry run complete. No auth users changed.")
        return 0

    if not args.confirm:
        raise SystemExit("Use --apply --confirm to create auth users")

    backup_dir = DATA_DIR.parent / "csv_migration_backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(DATA_DIR / "users.csv", backup_dir / "users.csv")

    created = 0
    skipped = len(csv_users) - len(missing)
    for user in missing:
        attributes = {
            "id": user["id"],
            "email": user["email"],
            "password_hash": user["password_hash"],
            "email_confirm": True,
        }
        client.auth.admin.create_user(attributes)
        created += 1

    print(f"Auth migration applied: created={created} skipped={skipped}")
    print(f"CSV backup: {backup_dir / 'users.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
