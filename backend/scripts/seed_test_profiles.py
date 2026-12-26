import argparse
import csv
import os
import sys
from datetime import date, timedelta
from pathlib import Path
from random import Random

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.security import hash_password
from app.repositories.csv_repository import CSVRepository


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
SEED_EMAIL_DOMAIN = "@example.test"
SEED_EMAIL_PREFIX = "seed.user."

NAMES = [
    "Aarohi", "Aditi", "Ananya", "Anika", "Arjun", "Bhavya", "Diya", "Gaurav", "Hina", "Ishita",
    "Jiya", "Karan", "Kavya", "Meher", "Mohit", "Naina", "Neha", "Ojas", "Pooja", "Raghav",
    "Rhea", "Ritika", "Rohan", "Saanvi", "Sanya", "Siddharth", "Tanya", "Vaibhav", "Vansh", "Yash",
    "Zara", "Aisha", "Aman", "Bharat", "Chetan", "Esha", "Ira", "Kunal", "Mira", "Nandini",
    "Pranav", "Riya", "Sakshi", "Samaira", "Tarun", "Urvi", "Ved", "Yamini", "Zoya", "Akarsh",
]

CITIES = ["Delhi", "Mumbai", "Bengaluru", "Pune", "Hyderabad", "Chennai", "Jaipur", "Lucknow", "Ahmedabad", "Kolkata"]
OCCUPATIONS = ["Product Designer", "Software Engineer", "Teacher", "Architect", "Doctor", "Lawyer", "Consultant", "Photographer", "Marketing Manager", "UX Researcher"]
BIOS = [
    "Coffee, long walks, and a good conversation.",
    "Looking for someone kind, ambitious, and easy to laugh with.",
    "I enjoy music, weekend getaways, and honest people.",
    "Curious, grounded, and always up for a new food spot.",
    "I like thoughtful conversations and slow travel.",
    "A quiet introvert who loves meaningful connection.",
    "Strong values, good humour, and a love for simple joys.",
    "I enjoy working on creative projects and building a happy life together.",
]
INTERESTS = [
    "travel", "music", "food", "reading", "hiking", "movies", "photography", "gaming", "art", "yoga",
    "running", "tech", "dance", "cooking", "books", "fitness", "podcasts", "chess", "wellness", "nature"
]
GENDERS = ["Woman", "Man", "Non-binary"]


def _is_production_environment() -> bool:
    environment = os.getenv("APP_ENV", "development").strip().lower()
    return environment in {"prod", "production", "live"}


def _is_supabase_enabled() -> bool:
    return os.getenv("USE_SUPABASE", "false").strip().lower() in {"1", "true", "yes", "on"}


def _data_dir() -> Path:
    return Path(os.getenv("DATINGAPP_DATA_DIR", DATA_DIR))


def _is_generated_test_row(row: dict) -> bool:
    if not isinstance(row, dict):
        return False
    email_value = str(row.get("email", "")).lower()
    if row.get("is_test_data", "").strip().lower() != "true":
        return False
    return email_value.startswith(SEED_EMAIL_PREFIX) and email_value.endswith(SEED_EMAIL_DOMAIN)


def _read_csv(path: Path) -> list[dict]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def _write_csv(path: Path, rows: list[dict]):
    if not rows:
        path.write_text("", encoding="utf-8")
        return

    fieldnames = list(rows[0].keys())
    for row in rows[1:]:
        for key in row.keys():
            if key not in fieldnames:
                fieldnames.append(key)

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction="ignore", restval="")
        writer.writeheader()
        writer.writerows(rows)


def remove_generated_test_data() -> dict:
    summary = {"users_removed": 0, "profiles_removed": 0, "preferences_removed": 0}

    for filename, key in [("users.csv", "users"), ("profiles.csv", "profiles"), ("preferences.csv", "preferences")]:
        path = _data_dir() / filename
        if not path.exists():
            continue

        rows = _read_csv(path)
        kept = [row for row in rows if not _is_generated_test_row(row)]
        if len(kept) != len(rows):
            _write_csv(path, kept)
        summary[f"{key}_removed"] = len(rows) - len(kept)

    return summary


def _random_birth_date(rng: Random) -> str:
    today = date.today()
    start = today.replace(year=today.year - 35)
    end = today.replace(year=today.year - 21)
    delta_days = (end - start).days
    random_day = start + timedelta(days=rng.randint(0, delta_days))
    return random_day.isoformat()


def seed_test_profiles(count: int = 50, dry_run: bool = False) -> dict:
    if _is_production_environment():
        raise ValueError("Refusing to seed test profiles in production mode.")
    if _is_supabase_enabled():
        raise ValueError("Refusing to seed test data while Supabase mode is enabled.")

    if count <= 0:
        raise ValueError("Seed count must be greater than zero.")

    repo = CSVRepository()

    if dry_run:
        skipped = 0
        for index in range(1, count + 1):
            email = f"{SEED_EMAIL_PREFIX}{index:02d}{SEED_EMAIL_DOMAIN}"
            if repo.get_user_by_email(email) is not None:
                skipped += 1

        created = count - skipped
        return {
            "requested": count,
            "created_users": created,
            "created_profiles": created,
            "created_preferences": created,
            "skipped": skipped,
            "dry_run": True,
        }

    password = os.getenv("DATINGAPP_SEED_PASSWORD")
    if not password:
        raise ValueError("Set DATINGAPP_SEED_PASSWORD before seeding test profiles.")

    rng = Random(2026)
    summary = {
        "requested": count,
        "created_users": 0,
        "created_profiles": 0,
        "created_preferences": 0,
        "skipped": 0,
        "dry_run": dry_run,
    }

    for index in range(1, count + 1):
        email = f"{SEED_EMAIL_PREFIX}{index:02d}{SEED_EMAIL_DOMAIN}"
        existing_user = repo.get_user_by_email(email)
        if existing_user is not None:
            summary["skipped"] += 1
            continue

        if dry_run:
            summary["created_users"] += 1
            summary["created_profiles"] += 1
            summary["created_preferences"] += 1
            continue

        user_id = repo.create_user(
            email=email,
            password_hash=hash_password(password),
            role="user",
            is_test_data=True,
        )["id"]

        gender = GENDERS[index % len(GENDERS)]
        name = NAMES[(index - 1) % len(NAMES)]
        city = CITIES[(index - 1) % len(CITIES)]
        occupation = OCCUPATIONS[(index - 1) % len(OCCUPATIONS)]
        bio = BIOS[(index - 1) % len(BIOS)]
        interest_start = ((index - 1) * 2) % len(INTERESTS)
        interests = ", ".join(
            INTERESTS[(interest_start + offset) % len(INTERESTS)]
            for offset in range(3)
        )

        profile = {
            "id": user_id,
            "name": name,
            "gender": gender,
            "date_of_birth": _random_birth_date(rng),
            "bio": bio,
            "occupation": occupation,
            "city": city,
            "profile_image_url": "",
            "created_at": repo._now(),
            "updated_at": repo._now(),
            "is_test_data": "true",
            "interests": interests,
            "profile_prompts": "What makes you laugh?",
        }
        repo.create_profile(profile)

        preference = {
            "user_id": user_id,
            "gender": "Any" if index % 3 == 0 else ("Woman" if gender == "Man" else "Man"),
            "min_age": 22,
            "max_age": 35,
            "city": city,
            "distance_km": 100,
            "created_at": repo._now(),
            "updated_at": repo._now(),
            "is_test_data": "true",
        }
        repo.create_preferences(preference)

        summary["created_users"] += 1
        summary["created_profiles"] += 1
        summary["created_preferences"] += 1

    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Seed synthetic dating profiles for development use.")
    parser.add_argument("--count", type=int, default=50, help="Number of synthetic users/profiles to create.")
    parser.add_argument("--dry-run", action="store_true", help="Preview how many records would be created without writing data.")
    parser.add_argument("--clean", action="store_true", help="Remove only records marked as test data.")
    args = parser.parse_args()

    if args.clean:
        result = remove_generated_test_data()
        print(f"Removed {result['users_removed']} user rows, {result['profiles_removed']} profile rows, and {result['preferences_removed']} preference rows.")
        return 0

    try:
        result = seed_test_profiles(count=args.count, dry_run=args.dry_run)
    except ValueError as exc:
        print(f"Seed aborted: {exc}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(
            "Dry run: "
            f"{result['created_profiles']} synthetic profiles would be created "
            f"and {result['skipped']} existing seed profiles would be skipped."
        )
    else:
        print(f"Seed completed: {result['created_users']} users, {result['created_profiles']} profiles, and {result['created_preferences']} preferences created.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
