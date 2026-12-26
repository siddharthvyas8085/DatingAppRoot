import json

from app.repositories.factory import get_repository

repository = get_repository()

JSON_PROFILE_FIELDS = {
    "languages",
    "interests",
    "hobbies",
    "relationship_preferences",
    "profile_prompts",
}


class ProfileService:
    def _serialize_profile(self, profile_data: dict) -> dict:
        serialized = dict(profile_data)
        for field in JSON_PROFILE_FIELDS:
            value = serialized.get(field)
            if value is not None:
                serialized[field] = json.dumps(value)
        return serialized

    def _deserialize_profile(self, profile: dict | None):
        if not profile:
            return profile

        deserialized = dict(profile)
        for field in JSON_PROFILE_FIELDS:
            value = deserialized.get(field)
            if isinstance(value, str) and value:
                try:
                    deserialized[field] = json.loads(value)
                except json.JSONDecodeError:
                    deserialized[field] = [item.strip() for item in value.split(",") if item.strip()]
            elif value == "":
                deserialized[field] = None

        height = deserialized.get("height")
        if height not in {None, ""}:
            deserialized["height"] = int(height)

        return deserialized

    def create_profile(
        self,
        user_id: str,
        profile_data: dict,
    ):

        existing_profile = repository.get_profile(user_id)

        if existing_profile:
            raise ValueError(
                "Profile already exists"
            )

        profile = {
            "id": user_id,
            **self._serialize_profile(profile_data),
            "created_at": repository._now(),
            "updated_at": repository._now(),
        }

        return self._deserialize_profile(repository.create_profile(profile))

    def get_profile(self, user_id: str):

        profile = repository.get_profile(user_id)

        if not profile:
            raise ValueError(
                "Profile not found"
            )

        return self._deserialize_profile(profile)

    def update_profile(
        self,
        user_id: str,
        profile_data: dict,
    ):

        existing_profile = repository.get_profile(user_id)

        if not existing_profile:
            raise ValueError(
                "Profile not found"
            )

        # Only update fields actually supplied
        updates = self._serialize_profile({
            key: value
            for key, value in profile_data.items()
            if value is not None
        })

        return self._deserialize_profile(repository.update_profile(user_id, updates))


profile_service = ProfileService()
