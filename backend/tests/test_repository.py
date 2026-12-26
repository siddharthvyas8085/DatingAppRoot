import pytest

from app.repositories.csv_repository import CSVRepository
from app.repositories.factory import get_repository


def test_create_user():

    repository = CSVRepository()

    user = repository.create_user(
        email="test@example.com",
        password_hash="hashed-password"
    )

    assert user["email"] == "test@example.com"

    saved_user = repository.get_user_by_id(user["id"])

    assert saved_user is not None
    assert saved_user["email"] == "test@example.com"


def test_repository_factory_falls_back_to_csv_when_supabase_not_configured(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("USE_SUPABASE", "true")
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_SECRET_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_SERVICE_ROLE_KEY", raising=False)

    repository = get_repository()

    assert isinstance(repository, CSVRepository)


def test_repository_factory_falls_back_to_csv_when_supabase_is_incompatible(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("USE_SUPABASE", "true")
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "test-key")

    def fake_supabase_repository():
        raise RuntimeError("public.users table not found")

    import app.repositories.factory as factory_module
    monkeypatch.setattr(factory_module, "SupabaseRepository", fake_supabase_repository)

    repository = get_repository()
    assert isinstance(repository, CSVRepository)


def test_repository_factory_fails_closed_in_production_without_supabase(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("USE_SUPABASE", "false")

    with pytest.raises(RuntimeError, match="USE_SUPABASE=true"):
        get_repository()


def test_repository_factory_fails_closed_in_production_when_supabase_init_fails(monkeypatch):
    import app.repositories.factory as factory_module

    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("USE_SUPABASE", "true")
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_SECRET_KEY", "test-secret-key")
    monkeypatch.setattr(
        factory_module,
        "SupabaseRepository",
        lambda: (_ for _ in ()).throw(RuntimeError("not reachable")),
    )

    with pytest.raises(RuntimeError, match="could not be initialized"):
        get_repository()


def test_append_respects_existing_header_order(tmp_path):
    repository = CSVRepository()
    repository.data_dir = tmp_path

    (tmp_path / "profiles.csv").write_text(
        "id,name,gender,date_of_birth,city\n", encoding="utf-8"
    )

    # Keys deliberately in a different order from the header.
    repository._append(
        "profiles.csv",
        {"id": "p1", "name": "Asha", "date_of_birth": "1995-01-01", "gender": "Woman", "city": "Pune"},
    )

    row = repository._read("profiles.csv")[0]
    assert row["gender"] == "Woman"
    assert row["date_of_birth"] == "1995-01-01"
