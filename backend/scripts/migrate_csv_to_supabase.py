import argparse
import csv
import os
import shutil
import sys
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.getenv("DATINGAPP_DATA_DIR", BASE_DIR / "data"))

sys.path.insert(0, str(BASE_DIR))
from app.core.supabase_config import get_supabase_key, get_supabase_url

load_dotenv(BASE_DIR / ".env")

TABLE_FILES = {
    "profiles": "profiles.csv",
    "preferences": "preferences.csv",
    "likes": "likes.csv",
    "matches": "matches.csv",
    "messages": "messages.csv",
}

CONFLICT_KEYS = {
    "profiles": "id",
    "preferences": "user_id",
    "likes": "id",
    "matches": "id",
    "messages": "id",
}

ALLOWED_FIELDS = {
    "profiles": {
        "id", "name", "date_of_birth", "gender", "bio", "occupation", "city",
        "profile_image_url", "created_at", "updated_at",
    },
    "preferences": {
        "user_id", "min_age", "max_age", "city", "created_at", "updated_at",
    },
    "likes": {"id", "liker_id", "liked_id", "created_at"},
    "matches": {"id", "user1_id", "user2_id", "created_at"},
    "messages": {
        "id", "match_id", "sender_id", "receiver_id", "content",
        "created_at", "updated_at", "is_read", "read_at",
    },
}


def read_csv(filename: str) -> list[dict]:
    path = DATA_DIR / filename
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def backup_csv_files(backup_dir: Path) -> None:
    backup_dir.mkdir(parents=True, exist_ok=True)
    for filename in TABLE_FILES.values():
        source = DATA_DIR / filename
        if source.exists():
            shutil.copy2(source, backup_dir / filename)


def normalize_row(table: str, row: dict) -> dict:
    normalized = {
        key: value
        for key, value in row.items()
        if key in ALLOWED_FIELDS[table] and value != ""
    }
    if table == "messages" and "is_read" in normalized:
        normalized["is_read"] = str(normalized["is_read"]).lower() in {"true", "1", "yes"}
    return normalized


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
    summary = {}

    for table, filename in TABLE_FILES.items():
        csv_rows = read_csv(filename)
        rows = [normalize_row(table, row) for row in csv_rows if row]

        existing = client.table(table).select("*").limit(1000).execute()
        existing_count = len(existing.data)

        summary[table] = {
            "csv_rows": len(rows),
            "existing_supabase_rows": existing_count,
        }

    print("CSV to Supabase migration summary")
    for table, counts in summary.items():
        print(f"{table}: csv={counts['csv_rows']} existing={counts['existing_supabase_rows']}")

    if not args.apply:
        print("Dry run complete. No Supabase rows changed.")
        return 0

    if not args.confirm:
        raise SystemExit("Use --apply --confirm to write data")

    backup_dir = DATA_DIR.parent / "csv_migration_backups"
    backup_csv_files(backup_dir)

    for table, filename in TABLE_FILES.items():
        rows = [normalize_row(table, row) for row in read_csv(filename) if row]
        if not rows:
            continue

        for start in range(0, len(rows), 100):
            batch = rows[start:start + 100]
            client.table(table).upsert(
                batch,
                on_conflict=CONFLICT_KEYS[table],
            ).execute()

    print(f"Migration applied. CSV backups: {backup_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
