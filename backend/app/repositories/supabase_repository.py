import os
import json
from datetime import datetime, timezone
from typing import Optional

from dotenv import load_dotenv
from supabase import Client, create_client

from app.core.supabase_config import get_supabase_key, get_supabase_url

load_dotenv()


class SupabaseRepository:
    def __init__(self):
        url = get_supabase_url()
        key = get_supabase_key()

        if not url:
            raise ValueError("SUPABASE_URL is not configured")

        if not key:
            raise ValueError("SUPABASE_KEY is not configured")

        self.client: Client = create_client(url, key)

    def _now(self):
        return datetime.now(timezone.utc).isoformat()

    def health_check(self) -> None:
        self.client.table("profiles").select("id").limit(1).execute()

    # -------------------------
    # USERS
    # -------------------------

    def create_user(
        self,
        email: str,
        password_hash: str,
    ):
        user_id = str(__import__("uuid").uuid4())

        data = {
            "id": user_id,
            "email": email,
            "password_hash": password_hash,
            "created_at": self._now(),
        }

        response = (
            self.client
            .table("users")
            .insert(data)
            .execute()
        )

        return response.data[0]

    def get_user_by_email(
        self,
        email: str,
    ) -> Optional[dict]:

        response = (
            self.client
            .table("users")
            .select("*")
            .eq("email", email)
            .limit(1)
            .execute()
        )

        if not response.data:
            return None

        return response.data[0]

    def get_user_by_id(
        self,
        user_id: str,
    ) -> Optional[dict]:

        response = (
            self.client
            .table("users")
            .select("*")
            .eq("id", user_id)
            .limit(1)
            .execute()
        )

        if not response.data:
            return None

        return response.data[0]

    # -------------------------
    # PROFILES
    # -------------------------

    def create_profile(self, profile: dict):
        profile = self._normalize_profile_json_fields(profile)

        response = (
            self.client
            .table("profiles")
            .insert(profile)
            .execute()
        )

        return response.data[0]

    def _normalize_profile_json_fields(self, profile: dict) -> dict:
        normalized = dict(profile)
        for key in (
            "languages",
            "interests",
            "hobbies",
            "relationship_preferences",
            "profile_prompts",
        ):
            value = normalized.get(key)
            if isinstance(value, str):
                try:
                    normalized[key] = json.loads(value)
                except json.JSONDecodeError:
                    pass
        return normalized

    def get_profile(
        self,
        user_id: str,
    ) -> Optional[dict]:

        response = (
            self.client
            .table("profiles")
            .select("*")
            .eq("id", user_id)
            .limit(1)
            .execute()
        )

        if not response.data:
            return None

        return response.data[0]

    def get_all_profiles(self):

        response = (
            self.client
            .table("profiles")
            .select("*")
            .execute()
        )

        return response.data

    def update_profile(
        self,
        user_id: str,
        updates: dict,
    ):

        updates = self._normalize_profile_json_fields(updates)
        updates["updated_at"] = self._now()

        response = (
            self.client
            .table("profiles")
            .update(updates)
            .eq("id", user_id)
            .execute()
        )

        if not response.data:
            return None

        return response.data[0]

    # -------------------------
    # PREFERENCES
    # -------------------------

    def create_preferences(
        self,
        preferences: dict,
    ):

        response = (
            self.client
            .table("preferences")
            .insert(preferences)
            .execute()
        )

        return response.data[0]

    def get_preferences(
        self,
        user_id: str,
    ) -> Optional[dict]:

        response = (
            self.client
            .table("preferences")
            .select("*")
            .eq("user_id", user_id)
            .limit(1)
            .execute()
        )

        if not response.data:
            return None

        return response.data[0]

    def update_preferences(
        self,
        user_id: str,
        updates: dict,
    ):

        updates["updated_at"] = self._now()

        response = (
            self.client
            .table("preferences")
            .update(updates)
            .eq("user_id", user_id)
            .execute()
        )

        if not response.data:
            return None

        return response.data[0]

    # -------------------------
    # LIKES
    # -------------------------

    def create_like(
        self,
        liker_id: str,
        liked_id: str,
    ):

        data = {
            "liker_id": liker_id,
            "liked_id": liked_id,
            "created_at": self._now(),
        }

        response = (
            self.client
            .table("likes")
            .insert(data)
            .execute()
        )

        return response.data[0]

    def has_like(
        self,
        liker_id: str,
        liked_id: str,
    ) -> bool:

        response = (
            self.client
            .table("likes")
            .select("id")
            .eq("liker_id", liker_id)
            .eq("liked_id", liked_id)
            .limit(1)
            .execute()
        )

        return bool(response.data)

    def create_pass(self, passer_id: str, passed_id: str):
        response = (
            self.client.table("passes")
            .upsert(
                {"passer_id": passer_id, "passed_id": passed_id},
                on_conflict="passer_id,passed_id",
            )
            .execute()
        )
        return response.data[0]

    def get_interacted_profile_ids(self, user_id: str) -> set[str]:
        likes = (
            self.client.table("likes")
            .select("liked_id")
            .eq("liker_id", user_id)
            .execute()
        ).data or []
        passes = (
            self.client.table("passes")
            .select("passed_id")
            .eq("passer_id", user_id)
            .execute()
        ).data or []
        blocked_by_user = (
            self.client.table("blocks")
            .select("blocked_id")
            .eq("blocker_id", user_id)
            .execute()
        ).data or []
        blocked_user = (
            self.client.table("blocks")
            .select("blocker_id")
            .eq("blocked_id", user_id)
            .execute()
        ).data or []
        liked_ids = {str(row["liked_id"]) for row in likes if row.get("liked_id")}
        passed_ids = {str(row["passed_id"]) for row in passes if row.get("passed_id")}
        blocked_ids = {str(row["blocked_id"]) for row in blocked_by_user if row.get("blocked_id")}
        blocked_ids.update(str(row["blocker_id"]) for row in blocked_user if row.get("blocker_id"))
        return liked_ids | passed_ids | blocked_ids

    def are_users_blocked(self, user1_id: str, user2_id: str) -> bool:
        response = (
            self.client.table("blocks")
            .select("id")
            .or_(
                f"and(blocker_id.eq.{user1_id},blocked_id.eq.{user2_id}),"
                f"and(blocker_id.eq.{user2_id},blocked_id.eq.{user1_id})"
            )
            .limit(1)
            .execute()
        )
        return bool(response.data)

    # -------------------------
    # MATCHES
    # -------------------------

    def create_match(
        self,
        user1_id: str,
        user2_id: str,
    ):

        existing = self.get_match_between_users(user1_id, user2_id)
        if existing:
            return existing

        data = {
            "user1_id": user1_id,
            "user2_id": user2_id,
            "created_at": self._now(),
        }

        try:
            response = (
                self.client
                .table("matches")
                .insert(data)
                .execute()
            )
        except Exception:
            # A concurrent mutual-like request may win the unique pair insert.
            existing = self.get_match_between_users(user1_id, user2_id)
            if existing:
                return existing
            raise

        return response.data[0]

    def get_match_between_users(self, user1_id: str, user2_id: str):
        response = (
            self.client.table("matches")
            .select("*")
            .or_(
                f"and(user1_id.eq.{user1_id},user2_id.eq.{user2_id}),"
                f"and(user1_id.eq.{user2_id},user2_id.eq.{user1_id})"
            )
            .limit(1)
            .execute()
        )
        return response.data[0] if response.data else None

    def get_user_matches(
        self,
        user_id: str,
    ):

        response = (
            self.client
            .table("matches")
            .select("*")
            .or_(
                f"user1_id.eq.{user_id},"
                f"user2_id.eq.{user_id}"
            )
            .execute()
        )

        return response.data

    def get_match_by_id(self, match_id: str):
        response = (
            self.client
            .table("matches")
            .select("*")
            .eq("id", match_id)
            .limit(1)
            .execute()
        )
        return response.data[0] if response.data else None

    # -------------------------
    # MESSAGES
    # -------------------------

    def create_message(
        self,
        match_id: str,
        sender_id: str,
        receiver_id: str,
        content: str,
    ):
        timestamp = self._now()
        data = {
            "match_id": match_id,
            "sender_id": sender_id,
            "receiver_id": receiver_id,
            "content": content,
            "created_at": timestamp,
            "updated_at": timestamp,
            "is_read": False,
            "read_at": None,
        }

        response = (
            self.client
            .table("messages")
            .insert(data)
            .execute()
        )

        return response.data[0]

    def get_messages(
        self,
        match_id: str,
    ):

        response = (
            self.client
            .table("messages")
            .select("*")
            .eq("match_id", match_id)
            .order("created_at")
            .execute()
        )

        return response.data

    def mark_messages_read(self, match_id: str, receiver_id: str) -> int:
        timestamp = self._now()
        response = (
            self.client
            .table("messages")
            .update({"is_read": True, "read_at": timestamp, "updated_at": timestamp})
            .eq("match_id", match_id)
            .eq("receiver_id", receiver_id)
            .eq("is_read", False)
            .execute()
        )
        return len(response.data or [])

    def create_block(self, blocker_id: str, blocked_id: str):
        response = (
            self.client.table("blocks")
            .upsert(
                {"blocker_id": blocker_id, "blocked_id": blocked_id},
                on_conflict="blocker_id,blocked_id",
            )
            .execute()
        )
        return response.data[0]

    def create_report(self, reporter_id: str, reported_id: str, reason: str):
        response = (
            self.client.table("reports")
            .insert({"reporter_id": reporter_id, "reported_id": reported_id, "reason": reason})
            .execute()
        )
        return response.data[0]

    def unmatch_users(self, user1_id: str, user2_id: str):
        response = self.client.rpc(
            "unmatch_users",
            {"p_user1_id": user1_id, "p_user2_id": user2_id},
        ).execute()
        result = response.data
        if isinstance(result, list):
            result = result[0] if result else None
        if result == "unmatched":
            return {"status": "unmatched", "user1_id": user1_id, "user2_id": user2_id}
        return {"status": "not_found"}

