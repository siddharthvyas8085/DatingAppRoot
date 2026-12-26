import os

from app.core.supabase_config import get_supabase_key, get_supabase_url
from app.repositories.csv_repository import CSVRepository
from app.repositories.supabase_repository import SupabaseRepository


def get_repository():
    """Return the active repository implementation.

    CSV is the default for local development until Supabase is explicitly
    enabled and the schema matches the application contract.
    """
    app_env = os.getenv("APP_ENV", "development").strip().lower()
    production = app_env in {"prod", "production", "live"}
    use_supabase = os.getenv("USE_SUPABASE", "false").strip().lower()

    if use_supabase not in {"1", "true", "yes", "on"}:
        if production:
            raise RuntimeError("Production requires USE_SUPABASE=true.")
        return CSVRepository()

    supabase_url = get_supabase_url()
    supabase_key = get_supabase_key()
    has_server_key = bool(
        os.getenv("SUPABASE_SECRET_KEY")
        or os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    )

    if not (supabase_url and supabase_key):
        if production:
            raise RuntimeError("Production requires SUPABASE_URL and a server-side Supabase key.")
        return CSVRepository()

    if production and not has_server_key:
        raise RuntimeError(
            "Production requires SUPABASE_SECRET_KEY or SUPABASE_SERVICE_ROLE_KEY."
        )

    try:
        return SupabaseRepository()
    except Exception as error:
        if production:
            raise RuntimeError("The production Supabase repository could not be initialized.") from error
        return CSVRepository()
