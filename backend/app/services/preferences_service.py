import unicodedata
from datetime import date

from app.repositories.factory import get_repository


def _normalize_gender(gender: str | None) -> str | None:
    if gender is None:
        return None

    normalized = " ".join(str(gender).strip().lower().replace("-", " ").split())
    aliases = {
        "female": "woman",
        "woman": "woman",
        "male": "man",
        "man": "man",
        "nonbinary": "non binary",
        "non binary": "non binary",
    }
    return aliases.get(normalized, normalized)


def _normalize_city(city: str | None) -> str:
    if city is None:
        return ""

    normalized = unicodedata.normalize("NFKC", str(city)).casefold()
    return " ".join(normalized.split())


class PreferencesService:
    def create_preferences(self, user_id: str, preferences_data: dict):
        repository = get_repository()
        self._validate_age_range(preferences_data)

        existing = repository.get_preferences(user_id)
        if existing:
            updates = {key: value for key, value in preferences_data.items() if value is not None}
            updated = repository.update_preferences(user_id, updates)
            if updated is None:
                raise ValueError("Preferences not found")
            return updated

        preferences = {
            "user_id": user_id,
            **preferences_data,
            "created_at": repository._now(),
            "updated_at": repository._now(),
        }
        return repository.create_preferences(preferences)

    def get_preferences(self, user_id: str):
        repository = get_repository()
        preferences = repository.get_preferences(user_id)
        if not preferences:
            raise ValueError("Preferences not found")
        return preferences

    def update_preferences(self, user_id: str, preferences_data: dict):
        repository = get_repository()
        existing = repository.get_preferences(user_id)
        if not existing:
            raise ValueError("Preferences not found")

        updates = {key: value for key, value in preferences_data.items() if value is not None}
        merged = {**existing, **updates}
        self._validate_age_range(merged)

        updated = repository.update_preferences(user_id, updates)
        if updated is None:
            raise ValueError("Preferences not found")
        return updated

    def discover_profiles(self, user_id: str):
        repository = get_repository()
        profiles = repository.get_all_profiles()
        preferences = repository.get_preferences(user_id)
        interacted_ids = (
            repository.get_interacted_profile_ids(user_id)
            if hasattr(repository, "get_interacted_profile_ids")
            else set()
        )

        if not preferences:
            return [
                profile
                for profile in profiles
                if profile["id"] != user_id and profile["id"] not in interacted_ids
            ]

        gender = _normalize_gender(preferences.get("gender"))
        min_age = preferences.get("min_age")
        max_age = preferences.get("max_age")
        city = preferences.get("city")
        normalized_city = _normalize_city(city)
        filter_by_city = normalized_city not in {"", "any", "all cities"}

        results = []
        for profile in profiles:
            if profile["id"] == user_id:
                continue
            if profile["id"] in interacted_ids:
                continue
            if (
                gender
                and gender != "any"
                and profile.get("gender")
                and _normalize_gender(profile["gender"]) != gender
            ):
                continue
            if (
                filter_by_city
                and profile.get("city")
                and _normalize_city(profile["city"]) != normalized_city
            ):
                continue
            birth_year = profile.get("date_of_birth")
            if birth_year and (min_age is not None or max_age is not None):
                try:
                    if isinstance(birth_year, str):
                        birth_date = date.fromisoformat(birth_year)
                        today = date.today()
                        age = today.year - birth_date.year - (
                            (today.month, today.day) < (birth_date.month, birth_date.day)
                        )
                        if min_age is not None and age < min_age:
                            continue
                        if max_age is not None and age > max_age:
                            continue
                except Exception:
                    pass
            results.append(profile)

        return results

    def _validate_age_range(self, preferences_data: dict):
        min_age = preferences_data.get("min_age")
        max_age = preferences_data.get("max_age")

        if min_age is not None and max_age is not None and int(min_age) > int(max_age):
            raise ValueError("min_age cannot be greater than max_age")


preferences_service = PreferencesService()
