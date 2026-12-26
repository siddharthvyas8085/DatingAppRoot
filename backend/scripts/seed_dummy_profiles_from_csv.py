import argparse
import csv
import os
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.security import hash_password
from app.repositories.csv_repository import CSVRepository

BASE_DIR = Path(__file__).resolve().parents[1]
PROFILE_DIR = BASE_DIR / "data" / "dummy_images"
DEFAULT_PASSWORD = "DummyProfile!123"


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def is_production() -> bool:
    return os.getenv("APP_ENV", "development").strip().lower() in {
        "prod", "production", "live"
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args()

    if is_production():
        raise SystemExit("Refusing to seed dummy profiles in production")
    if os.getenv("USE_SUPABASE", "false").strip().lower() in {"1", "true", "yes", "on"}:
        raise SystemExit("Disable USE_SUPABASE before seeding local CSV profiles")

    profiles = read_csv(PROFILE_DIR / "profiles.csv")
    images = read_csv(PROFILE_DIR / "images.csv")
    if not profiles:
        raise SystemExit("No dummy profile manifest found")

    image_by_name = {
        row["fictional_label"]: row
        for row in images
    }

    repo = CSVRepository()
    password = os.getenv("DATINGAPP_SEED_PASSWORD", DEFAULT_PASSWORD)

    summary = {"created_users": 0, "created_profiles": 0, "created_preferences": 0, "skipped": 0}

    for index, profile in enumerate(profiles, start=1):
        email = f"dummy.profile.{index:02d}@example.test"
        existing = repo.get_user_by_email(email)
        if existing:
            summary["skipped"] += 1
            continue

        image = image_by_name.get(profile["name"], {})
        if not args.apply:
            summary["created_users"] += 1
            summary["created_profiles"] += 1
            summary["created_preferences"] += 1
            continue

        if not args.confirm:
            raise SystemExit("Use --apply --confirm to create dummy profiles")

        user_id = repo.create_user(
            email=email,
            password_hash=hash_password(password),
            role="user",
            is_test_data=True,
        )["id"]

        repo.create_profile({
            "id": user_id,
            "name": profile["name"],
            "date_of_birth": profile["date_of_birth"],
            "gender": profile["gender"],
            "bio": profile["bio"],
            "occupation": profile["occupation"],
            "city": profile["city"],
            "profile_image_url": image.get("image_url", profile["profile_image_url"]),
            "created_at": repo._now(),
            "updated_at": repo._now(),
            "is_test_data": "true",
        })

        repo.create_preferences({
            "user_id": user_id,
            "gender": "Any",
            "min_age": 22,
            "max_age": 40,
            "city": "Any",
            "distance_km": 100,
            "created_at": repo._now(),
            "updated_at": repo._now(),
            "is_test_data": "true",
        })

        summary["created_users"] += 1
        summary["created_profiles"] += 1
        summary["created_preferences"] += 1

    print(
        f"created_users={summary['created_users']} "
        f"created_profiles={summary['created_profiles']} "
        f"created_preferences={summary['created_preferences']} "
        f"skipped={summary['skipped']}"
    )
    if not args.apply:
        print("Dry run complete. No CSV data changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
