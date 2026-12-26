from datetime import date, datetime

from app.repositories.factory import get_repository
from app.schemas.chat import MAX_MESSAGE_LENGTH


class ChatService:
    def send_message(self, match_id: str, sender_id: str, content: str):
        repository = get_repository()
        if not content or not content.strip():
            raise ValueError("Message content cannot be empty")
        content = content.strip()
        if len(content) > MAX_MESSAGE_LENGTH:
            raise ValueError(f"Message content cannot exceed {MAX_MESSAGE_LENGTH} characters")

        match = self._require_match_member(repository, match_id, sender_id)
        receiver_id = match["user2_id"] if match["user1_id"] == sender_id else match["user1_id"]
        return self._normalize_message(
            repository.create_message(match_id, sender_id, receiver_id, content),
            match,
        )

    def get_messages_for_match(self, match_id: str, user_id: str, limit: int | None = None, offset: int = 0):
        repository = get_repository()
        match = self._require_match_member(repository, match_id, user_id)
        messages = self._get_valid_messages(repository, match)
        if limit is None:
            return messages

        total = len(messages)
        end = max(total - offset, 0)
        start = max(end - limit, 0)
        return {
            "items": messages[start:end],
            "limit": limit,
            "offset": offset,
            "has_more": start > 0,
        }

    def get_conversations(self, user_id: str):
        repository = get_repository()
        conversations = []
        for match in repository.get_user_matches(user_id):
            user1_id = match.get("user1_id")
            user2_id = match.get("user2_id")
            if user_id not in {user1_id, user2_id}:
                continue
            if repository.are_users_blocked(user1_id, user2_id):
                continue

            other_user_id = user2_id if user1_id == user_id else user1_id
            profile = repository.get_profile(other_user_id) if other_user_id else None
            profile_fields = {"id", "name", "city", "profile_image_url"}
            other_user = (
                {
                    **{key: value for key, value in profile.items() if key in profile_fields},
                    "age": self._profile_age(profile),
                }
                if profile
                else None
            )
            messages = self._get_valid_messages(repository, match)
            last_message = messages[-1] if messages else None
            unread_count = sum(
                1 for message in messages
                if message["receiver_id"] == user_id and not message["is_read"]
            )
            conversations.append({
                **match,
                "other_user": other_user,
                "last_message": last_message,
                "last_message_at": last_message["created_at"] if last_message else None,
                "unread_count": unread_count,
            })

        conversations.sort(key=lambda item: item.get("last_message_at") or item.get("created_at", ""), reverse=True)
        return conversations

    def _profile_age(self, profile: dict) -> int | None:
        value = profile.get("date_of_birth")
        if not value:
            return None
        try:
            birth_date = date.fromisoformat(str(value)[:10])
        except ValueError:
            return None

        today = date.today()
        return today.year - birth_date.year - (
            (today.month, today.day) < (birth_date.month, birth_date.day)
        )

    def mark_messages_read(self, match_id: str, user_id: str) -> int:
        repository = get_repository()
        self._require_match_member(repository, match_id, user_id)
        return repository.mark_messages_read(match_id, user_id)

    def _require_match_member(self, repository, match_id: str, user_id: str):
        match = repository.get_match_by_id(match_id)
        if not match or user_id not in {match.get("user1_id"), match.get("user2_id")}:
            raise ValueError("User is not a member of this match")
        if repository.are_users_blocked(match.get("user1_id"), match.get("user2_id")):
            raise ValueError("Conversation is unavailable")
        return match

    def _get_valid_messages(self, repository, match: dict) -> list[dict]:
        messages = []
        for record in repository.get_messages(match.get("id", "")):
            try:
                message = self._normalize_message(record, match)
            except (KeyError, TypeError, ValueError):
                continue
            if message:
                messages.append(message)
        return sorted(messages, key=lambda message: (message["created_at"], message["id"]))

    def _normalize_message(self, record: dict, match: dict) -> dict:
        match_id = match.get("id")
        sender_id = record.get("sender_id")
        participant_ids = {match.get("user1_id"), match.get("user2_id")}
        if (
            not record.get("id")
            or record.get("match_id") != match_id
            or sender_id not in participant_ids
            or not isinstance(record.get("content"), str)
            or not record["content"].strip()
            or len(record["content"]) > MAX_MESSAGE_LENGTH
        ):
            raise ValueError("Malformed message record")

        created_at = record.get("created_at")
        if not isinstance(created_at, str):
            raise ValueError("Malformed message timestamp")
        datetime.fromisoformat(created_at.replace("Z", "+00:00"))

        receiver_id = record.get("receiver_id") or next(
            (participant_id for participant_id in participant_ids if participant_id != sender_id),
            None,
        )
        if receiver_id not in participant_ids or receiver_id == sender_id:
            raise ValueError("Malformed message receiver")

        is_read = str(record.get("is_read", "false")).lower() in {"true", "1", "yes"}
        return {
            "id": str(record["id"]),
            "match_id": match_id,
            "sender_id": sender_id,
            "receiver_id": receiver_id,
            "content": record["content"].strip(),
            "created_at": created_at,
            "updated_at": record.get("updated_at") or created_at,
            "is_read": is_read,
            "read_at": record.get("read_at") or None,
        }


chat_service = ChatService()
