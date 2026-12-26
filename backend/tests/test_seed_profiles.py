from app.repositories.csv_repository import CSVRepository
from scripts.seed_test_profiles import seed_test_profiles


def test_seed_profiles_creates_test_data_for_fifty_profiles(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DATINGAPP_SEED_PASSWORD", "StrongSeedPass!123")

    result = seed_test_profiles(count=50, dry_run=False)

    assert result["created_users"] == 50
    assert result["created_profiles"] == 50
    assert result["created_preferences"] == 50

    repo = CSVRepository()
    users = repo.get_all_users()
    profiles = repo.get_all_profiles()
    assert len(users) == 50
    assert len(profiles) == 50
    assert all(user.get("is_test_data") == "true" for user in users)
    assert all(profile.get("is_test_data") == "true" for profile in profiles)
    assert all(user.get("password_hash") and not user.get("password_hash").startswith("StrongSeedPass") for user in users)


def test_seed_profiles_is_idempotent(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DATINGAPP_SEED_PASSWORD", "StrongSeedPass!123")

    first_run = seed_test_profiles(count=3, dry_run=False)
    second_run = seed_test_profiles(count=3, dry_run=False)

    assert first_run["created_users"] == 3
    assert second_run["skipped"] == 3

    repo = CSVRepository()
    users = repo.get_all_users()
    assert len([user for user in users if user.get("is_test_data") == "true"]) == 3
