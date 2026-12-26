from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.repositories.csv_repository import CSVRepository
from app.schemas.preferences import PreferencesCreate
from app.services.match_service import match_service
from app.services.preferences_service import preferences_service
from app.services.profile_service import profile_service

client = TestClient(app)


def test_preferences_round_trip():
    repo = CSVRepository()
    user_id = "user-preferences-1"

    repo.create_profile({
        "id": user_id,
        "name": "Alice",
        "gender": "female",
        "date_of_birth": "1995-01-01",
        "bio": "Looking for a serious relationship",
        "occupation": "Designer",
        "city": "Delhi",
        "profile_image_url": "",
        "created_at": repo._now(),
        "updated_at": repo._now(),
    })

    created = preferences_service.create_preferences(user_id, {
        "gender": "male",
        "min_age": 25,
        "max_age": 40,
        "city": "Delhi",
        "distance_km": 50,
    })

    assert created["user_id"] == user_id
    assert preferences_service.get_preferences(user_id)["city"] == "Delhi"

    updated = preferences_service.update_preferences(user_id, {
        "city": "Mumbai",
        "min_age": 26,
    })

    assert updated["city"] == "Mumbai"
    assert int(preferences_service.get_preferences(user_id)["min_age"]) == 26
    assert preferences_service.get_preferences(user_id)["city"] == "Mumbai"


def test_profile_service_persists_extended_mobile_profile_fields():
    user_id = "extended-profile-user"

    created = profile_service.create_profile(user_id, {
        "name": "Asha",
        "gender": "Woman",
        "date_of_birth": "1995-01-01",
        "bio": "Looking for thoughtful conversation",
        "occupation": "Designer",
        "city": "Pune",
        "profile_image_url": "",
        "education": "MBA",
        "height": 165,
        "languages": ["Hindi", "English"],
        "interests": ["music", "travel", "food"],
        "profile_prompts": [{"question": "Perfect Sunday?", "answer": "Coffee and a bookstore."}],
    })

    loaded = profile_service.get_profile(user_id)

    assert created["languages"] == ["Hindi", "English"]
    assert loaded["interests"] == ["music", "travel", "food"]
    assert loaded["profile_prompts"][0]["answer"] == "Coffee and a bookstore."


def test_preferences_reject_invalid_age_range():
    try:
        preferences_service.create_preferences("user-invalid-age", {
            "min_age": 45,
            "max_age": 30,
        })
    except ValueError as error:
        assert str(error) == "min_age cannot be greater than max_age"
    else:
        raise AssertionError("Expected invalid age range to be rejected")


def test_discovery_excludes_liked_and_passed_profiles_after_reload():
    repo = CSVRepository()
    current_user = "swipe-current"
    liked_user = "swipe-liked"
    passed_user = "swipe-passed"
    remaining_user = "swipe-remaining"

    for profile_id, name in [
        (current_user, "Current"),
        (liked_user, "Liked"),
        (passed_user, "Passed"),
        (remaining_user, "Remaining"),
    ]:
        repo.create_profile({
            "id": profile_id,
            "name": name,
            "gender": "Woman",
            "date_of_birth": "1995-01-01",
            "city": "Delhi",
            "created_at": repo._now(),
            "updated_at": repo._now(),
        })

    repo.create_like(current_user, liked_user)
    repo.create_pass(current_user, passed_user)

    discovered = preferences_service.discover_profiles(current_user)

    discovered_ids = {profile["id"] for profile in discovered}
    assert liked_user not in discovered_ids
    assert passed_user not in discovered_ids
    assert remaining_user in discovered_ids


def test_discovery_excludes_self_and_respects_preferences():
    repo = CSVRepository()
    user_id = "user-discovery-1"
    other_user = "user-discovery-2"

    repo.create_profile({
        "id": user_id,
        "name": "Alice",
        "gender": "female",
        "date_of_birth": "1996-01-01",
        "bio": "Introvert",
        "occupation": "Product",
        "city": "Delhi",
        "profile_image_url": "",
        "created_at": repo._now(),
        "updated_at": repo._now(),
    })

    repo.create_profile({
        "id": other_user,
        "name": "Bob",
        "gender": "male",
        "date_of_birth": "1990-01-01",
        "bio": "Outdoorsy",
        "occupation": "Engineer",
        "city": "Delhi",
        "profile_image_url": "",
        "created_at": repo._now(),
        "updated_at": repo._now(),
    })

    preferences_service.create_preferences(user_id, {
        "gender": "male",
        "min_age": 25,
        "max_age": 35,
        "city": "Delhi",
        "distance_km": 100,
    })

    discovered = preferences_service.discover_profiles(user_id)
    assert any(profile["id"] == other_user for profile in discovered)
    assert all(profile["id"] != user_id for profile in discovered)


def test_discovery_allows_any_gender_preference():
    repo = CSVRepository()
    user_id = "user-any-preference"
    other_user = "user-any-other"

    repo.create_profile({
        "id": user_id,
        "name": "Alice",
        "gender": "female",
        "date_of_birth": "1996-01-01",
        "bio": "Introvert",
        "occupation": "Product",
        "city": "Delhi",
        "profile_image_url": "",
        "created_at": repo._now(),
        "updated_at": repo._now(),
    })
    repo.create_profile({
        "id": other_user,
        "name": "Sam",
        "gender": "non-binary",
        "date_of_birth": "1995-01-01",
        "bio": "Reader",
        "occupation": "Writer",
        "city": "Delhi",
        "profile_image_url": "",
        "created_at": repo._now(),
        "updated_at": repo._now(),
    })

    preferences_service.create_preferences(user_id, {
        "gender": "Any",
        "min_age": 18,
        "max_age": 40,
        "city": "Delhi",
        "distance_km": 100,
    })

    discovered = preferences_service.discover_profiles(user_id)

    assert any(profile["id"] == other_user for profile in discovered)


def test_discovery_normalizes_gender_labels_and_all_city_filter():
    repo = CSVRepository()
    user_id = "user-broad-discovery"

    profiles = [
        (user_id, "User", "Man", "Pune"),
        ("woman-pune", "Woman Pune", "Woman", "Pune"),
        ("woman-mumbai", "Woman Mumbai", "female", "Mumbai"),
        ("man-pune", "Man Pune", "male", "Pune"),
        ("nonbinary-delhi", "Non-binary Delhi", "Non-binary", "Delhi"),
    ]

    for profile_id, name, gender, city in profiles:
        repo.create_profile({
            "id": profile_id,
            "name": name,
            "gender": gender,
            "date_of_birth": "1995-01-01",
            "city": city,
            "created_at": repo._now(),
            "updated_at": repo._now(),
        })

    preferences_service.create_preferences(user_id, {
        "gender": "Woman",
        "min_age": 18,
        "max_age": 80,
        "city": "Any",
    })

    discovered = preferences_service.discover_profiles(user_id)

    assert {profile["id"] for profile in discovered} == {"woman-pune", "woman-mumbai"}


def test_discovery_city_matching_ignores_case_unicode_width_and_extra_spaces():
    repo = CSVRepository()
    user_id = "user-city-normalization"
    matching_user = "user-fullwidth-city"
    other_city_user = "user-different-city"

    for profile_id, city in [
        (user_id, "Delhi"),
        (matching_user, "  ＰＵＮＥ  "),
        (other_city_user, "Mumbai"),
    ]:
        repo.create_profile({
            "id": profile_id,
            "name": profile_id,
            "gender": "woman",
            "date_of_birth": "1995-01-01",
            "city": city,
            "created_at": repo._now(),
            "updated_at": repo._now(),
        })

    preferences_service.create_preferences(user_id, {
        "gender": "Any",
        "min_age": 18,
        "max_age": 100,
        "city": "pUnE",
    })

    discovered = preferences_service.discover_profiles(user_id)

    assert {profile["id"] for profile in discovered} == {matching_user}


def test_preference_age_limit_includes_100_and_rejects_over_100():
    assert PreferencesCreate(min_age=18, max_age=100).max_age == 100

    try:
        PreferencesCreate(min_age=18, max_age=101)
    except ValidationError:
        pass
    else:
        raise AssertionError("Expected age above 100 to be rejected")


def test_like_flow_creates_match_when_mutual_like_happens():
    repo = CSVRepository()
    user_a = "like-user-a"
    user_b = "like-user-b"

    for profile_id, name in [(user_a, "A"), (user_b, "B")]:
        repo.create_profile({
            "id": profile_id,
            "name": name,
            "gender": "female" if profile_id == user_a else "male",
            "date_of_birth": "1994-01-01",
            "bio": "Test user",
            "occupation": "Engineer",
            "city": "Delhi",
            "profile_image_url": "",
            "created_at": repo._now(),
            "updated_at": repo._now(),
        })

    first_like = match_service.like_profile(user_a, user_b)
    assert first_like["matched"] is False

    second_like = match_service.like_profile(user_b, user_a)
    assert second_like["matched"] is True
    assert second_like["match"]["user1_id"] in {user_a, user_b}
    assert second_like["match"]["user2_id"] in {user_a, user_b}


def test_get_profile_by_id_route_requires_authentication():
    repo = CSVRepository()
    user_id = "profile-route-user"
    repo.create_profile({
        "id": user_id,
        "name": "Charlie",
        "gender": "male",
        "date_of_birth": "1992-02-02",
        "bio": "Looking for a thoughtful match",
        "occupation": "Teacher",
        "city": "Bengaluru",
        "profile_image_url": "",
        "created_at": repo._now(),
        "updated_at": repo._now(),
    })

    response = client.get(f"/profiles/{user_id}")

    assert response.status_code == 401
