import csv
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"


class CSVRepository:
    _messages_lock = Lock()

    def __init__(self):
        self.data_dir = Path(os.getenv("DATINGAPP_DATA_DIR", DATA_DIR))
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def _file_path(self, filename: str) -> Path:
        self.data_dir = Path(os.getenv("DATINGAPP_DATA_DIR", self.data_dir))
        self.data_dir.mkdir(parents=True, exist_ok=True)
        return self.data_dir / filename

    def _read(self, filename: str):
        file_path = self._file_path(filename)

        if not file_path.exists():
            return []

        with open(
            file_path,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            return list(csv.DictReader(file))

    def _write(self, filename: str, rows: list[dict]):
        file_path = self._file_path(filename)

        if not rows:
            with open(file_path, "w", newline="", encoding="utf-8") as file:
                file.write("")
            return

        fieldnames = list(rows[0].keys())
        for row in rows[1:]:
            for key in row.keys():
                if key not in fieldnames:
                    fieldnames.append(key)

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames,
                extrasaction="ignore",
                restval="",
            )

            writer.writeheader()
            writer.writerows(rows)

    def _append(self, filename: str, row: dict):
        file_path = self._file_path(filename)

        file_exists = file_path.exists()
        file_has_data = (
            file_exists
            and file_path.stat().st_size > 0
        )

        fieldnames = list(row.keys())
        if file_has_data:
            with open(file_path, "r", newline="", encoding="utf-8") as existing:
                header = next(csv.reader(existing), None)
            if header:
                fieldnames = list(header)
                header_changed = False
                for key in row.keys():
                    if key not in fieldnames:
                        fieldnames.append(key)
                        header_changed = True
                if header_changed:
                    rows = self._read(filename)
                    rows.append(row)
                    self._write(filename, rows)
                    return

        with open(
            file_path,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames,
                restval="",
                extrasaction="ignore",
            )

            if not file_has_data:
                writer.writeheader()

            writer.writerow(row)

    def _now(self):
        return datetime.now(timezone.utc).isoformat()

    # ============================================
    # USERS
    # ============================================

    def create_user(
        self,
        email: str,
        password_hash: str,
        role: str = "user",
        is_test_data: bool = False,
        user_id: str | None = None,
    ):

        user = {
            "id": user_id or str(uuid.uuid4()),
            "email": email,
            "password_hash": password_hash,
            "created_at": self._now(),
            "role": role,
            "is_test_data": str(is_test_data).lower(),
        }
        file_path = self._file_path("users.csv")
        if not file_path.exists() or file_path.stat().st_size == 0:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=["id", "email", "password_hash", "created_at", "role", "is_test_data"]
                )
                writer.writeheader()

        self._append("users.csv", user)

        return user

    def get_all_users(self):
        return self._read("users.csv")

    def get_user_by_email(self, email: str):

        users = self._read("users.csv")

        for user in users:
            if user.get("email", "").lower() == email.lower():
                return user

        return None

    def get_user_by_id(self, user_id: str):

        users = self._read("users.csv")

        for user in users:
            if user.get("id") == user_id:
                return user

        return None

    # ============================================
    # PROFILES
    # ============================================

    def create_profile(self, profile: dict):
        self._append("profiles.csv", profile)

        return profile

    def get_profile(self, user_id: str):

        profiles = self._read("profiles.csv")

        for profile in profiles:
            if profile["id"] == user_id:
                return profile

        return None

    def get_all_profiles(self):

        return self._read("profiles.csv")

    def update_profile(
        self,
        user_id: str,
        updates: dict
    ):

        profiles = self._read("profiles.csv")

        for profile in profiles:

            if profile["id"] == user_id:

                profile.update(updates)
                profile["updated_at"] = self._now()

        self._write("profiles.csv", profiles)

        return self.get_profile(user_id)

    # ============================================
    # PREFERENCES
    # ============================================

    def create_preferences(
        self,
        preferences: dict
    ):

        self._append(
            "preferences.csv",
            preferences
        )

        return preferences

    def update_preferences(
        self,
        user_id: str,
        updates: dict
    ):

        preferences = self._read("preferences.csv")

        for preference in preferences:

            if preference["user_id"] == user_id:

                preference.update(updates)
                preference["updated_at"] = self._now()
                self._write("preferences.csv", preferences)
                return preference

        return None

    def get_preferences(self, user_id: str):

        preferences = self._read(
            "preferences.csv"
        )

        for preference in preferences:

            if preference["user_id"] == user_id:
                return preference

        return None

    # ============================================
    # LIKES
    # ============================================

    def create_like(
        self,
        liker_id: str,
        liked_id: str
    ):

        likes = self._read("likes.csv")

        for like in likes:

            if (
                like["liker_id"] == liker_id
                and like["liked_id"] == liked_id
            ):
                return like

        like = {
            "id": str(uuid.uuid4()),
            "liker_id": liker_id,
            "liked_id": liked_id,
            "created_at": self._now(),
        }
        file_path = self._file_path("likes.csv")
        # Ensure likes.csv exists with the correct headers
        if not file_path.exists() or file_path.stat().st_size == 0:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=["id", "liker_id", "liked_id", "created_at"]
                )
                writer.writeheader()
        self._append("likes.csv", like)

        return like

    def has_like(
        self,
        liker_id: str,
        liked_id: str
    ):

        likes = self._read("likes.csv")

        return any(
            like["liker_id"] == liker_id
            and like["liked_id"] == liked_id
            for like in likes
        )

    def create_pass(self, passer_id: str, passed_id: str):
        passes = self._read("passes.csv")
        for record in passes:
            if record["passer_id"] == passer_id and record["passed_id"] == passed_id:
                return record

        record = {
            "id": str(uuid.uuid4()),
            "passer_id": passer_id,
            "passed_id": passed_id,
            "created_at": self._now(),
        }
        self._append("passes.csv", record)
        return record

    def get_interacted_profile_ids(self, user_id: str) -> set[str]:
        liked_ids = {
            like["liked_id"]
            for like in self._read("likes.csv")
            if like["liker_id"] == user_id
        }
        passed_ids = {
            record["passed_id"]
            for record in self._read("passes.csv")
            if record["passer_id"] == user_id
        }
        blocked_ids = {
            record["blocked_id"]
            for record in self._read("blocks.csv")
            if record.get("blocker_id") == user_id
        } | {
            record["blocker_id"]
            for record in self._read("blocks.csv")
            if record.get("blocked_id") == user_id
        }
        return liked_ids | passed_ids | blocked_ids

    def are_users_blocked(self, user1_id: str, user2_id: str) -> bool:
        return any(
            (record.get("blocker_id"), record.get("blocked_id"))
            in {(user1_id, user2_id), (user2_id, user1_id)}
            for record in self._read("blocks.csv")
        )

    # ============================================
    # MATCHES
    # ============================================

    def create_match(
        self,
        user1_id: str,
        user2_id: str
    ):

        matches = self._read("matches.csv")

        for match in matches:

            if (
                {
                    match["user1_id"],
                    match["user2_id"]
                }
                ==
                {
                    user1_id,
                    user2_id
                }
            ):
                return match

        match = {
            "id": str(uuid.uuid4()),
            "user1_id": user1_id,
            "user2_id": user2_id,
            "created_at": self._now(),
        }
        file_path = self._file_path("matches.csv")
        # Ensure matches.csv exists with the correct headers
        if not file_path.exists() or file_path.stat().st_size == 0:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(
                    f,
                            fieldnames=["id", "user1_id", "user2_id", "created_at"]
                        )
                writer.writeheader()
        self._append("matches.csv", match)

        return match

    def get_user_matches(self, user_id: str):

        matches = self._read("matches.csv")

        return [
            match
            for match in matches
            if (
                match.get("user1_id") == user_id
                or match.get("user2_id") == user_id
            )
        ]

    def get_match_by_id(self, match_id: str):
        return next(
            (match for match in self._read("matches.csv") if match.get("id") == match_id),
            None,
        )

    # ============================================
    # MESSAGES
    # ============================================

    def create_message(
        self,
        match_id: str,
        sender_id: str,
        receiver_id: str,
        content: str
    ):
        with self._messages_lock:
            existing_ids = {
                row.get("id") for row in self._read("messages.csv") if row.get("id")
            }
            message_id = str(uuid.uuid4())
            while message_id in existing_ids:
                message_id = str(uuid.uuid4())

            timestamp = self._now()
            message = {
                "id": message_id,
                "match_id": match_id,
                "sender_id": sender_id,
                "receiver_id": receiver_id,
                "content": content,
                "created_at": timestamp,
                "updated_at": timestamp,
                "is_read": False,
                "read_at": "",
            }
            self._append("messages.csv", message)
            return message

    def get_messages(self, match_id: str):
        messages = self._read("messages.csv")
        return [
            message
            for message in messages
            if message.get("match_id") == match_id
        ]

    def mark_messages_read(self, match_id: str, receiver_id: str) -> int:
        with self._messages_lock:
            match = self.get_match_by_id(match_id)
            if not match:
                return 0

            participant_ids = {match.get("user1_id"), match.get("user2_id")}
            if receiver_id not in participant_ids:
                return 0

            timestamp = self._now()
            messages = self._read("messages.csv")
            updated_count = 0
            for message in messages:
                if message.get("match_id") != match_id:
                    continue

                sender_id = message.get("sender_id")
                content = message.get("content")
                created_at = message.get("created_at")
                try:
                    datetime.fromisoformat(str(created_at).replace("Z", "+00:00"))
                except ValueError:
                    continue
                if (
                    not message.get("id")
                    or sender_id not in participant_ids
                    or not isinstance(content, str)
                    or not content.strip()
                ):
                    continue

                inferred_receiver = next(
                    (participant_id for participant_id in participant_ids if participant_id != sender_id),
                    None,
                )
                message_receiver = message.get("receiver_id") or inferred_receiver
                is_read = str(message.get("is_read", "false")).lower() in {"true", "1", "yes"}
                if message_receiver == receiver_id and not is_read:
                    message["receiver_id"] = receiver_id
                    message["is_read"] = "true"
                    message["read_at"] = timestamp
                    message["updated_at"] = timestamp
                    updated_count += 1

            if updated_count:
                self._write("messages.csv", messages)
            return updated_count


repository = CSVRepository()
