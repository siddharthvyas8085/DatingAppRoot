from fastapi.testclient import TestClient

from app.core.security import create_access_token
from app.main import app
from app.repositories.csv_repository import CSVRepository
from app.services.chat_service import chat_service
from app.services.safety_service import safety_service

client = TestClient(app)


def _authorized_user(repo: CSVRepository, user_id: str) -> dict[str, str]:
    user = repo.create_user(f"{user_id}@example.test", "unused", user_id=user_id)
    return {"Authorization": f"Bearer {create_access_token(user['id'])}"}


def _profile(repo: CSVRepository, user_id: str, name: str) -> None:
    repo.create_profile({
        "id": user_id,
        "name": name,
        "bio": "Private profile detail",
        "profile_image_url": "",
        "created_at": repo._now(),
        "updated_at": repo._now(),
    })


def test_chat_endpoints_require_valid_authentication():
    requests = [
        ("GET", "/matches", None),
        ("GET", "/matches/some-match/messages", None),
        ("POST", "/matches/some-match/messages", {"content": "Hi"}),
        ("PATCH", "/matches/some-match/messages/read", None),
    ]
    invalid_headers = {"Authorization": "Bearer invalid"}

    for method, path, body in requests:
        unauthenticated = client.request(method, path, json=body)
        invalid_token = client.request(method, path, headers=invalid_headers, json=body)
        assert unauthenticated.status_code == 401
        assert invalid_token.status_code == 401


def test_match_chat_api_privacy_pagination_and_read_receipts():
    repo = CSVRepository()
    alice = _authorized_user(repo, "chat-alice")
    bob = _authorized_user(repo, "chat-bob")
    outsider = _authorized_user(repo, "chat-outsider")
    outsider_peer = _authorized_user(repo, "chat-outsider-peer")
    _profile(repo, "chat-alice", "Alice")
    _profile(repo, "chat-bob", "Bob")

    match = repo.create_match("chat-alice", "chat-bob")
    outsider_match = repo.create_match("chat-outsider", "chat-outsider-peer")
    match_id = match["id"]

    assert client.get("/matches", headers=alice).status_code == 200
    assert client.get(f"/matches/{match_id}/messages", headers=outsider).status_code == 404
    assert client.patch(f"/matches/{match_id}/messages/read", headers=outsider).status_code == 404
    assert client.post(
        f"/matches/{match_id}/messages",
        headers=outsider,
        json={"content": "Not for this conversation"},
    ).status_code == 404

    empty_message = client.post(
        f"/matches/{match_id}/messages", headers=alice, json={"content": "   "}
    )
    too_long = client.post(
        f"/matches/{match_id}/messages",
        headers=alice,
        json={"content": "x" * 2001},
    )
    spoofed_sender = client.post(
        f"/matches/{match_id}/messages",
        headers=alice,
        json={"content": "Hello", "sender_id": "chat-bob"},
    )
    assert empty_message.status_code == 422
    assert too_long.status_code == 422
    assert spoofed_sender.status_code == 422

    sent_messages = []
    for content in ["First", "Second", "Third"]:
        response = client.post(
            f"/matches/{match_id}/messages",
            headers=alice,
            json={"content": content},
        )
        assert response.status_code == 201
        sent_messages.append(response.json())

    repo._append("messages.csv", {
        "id": "malformed-message",
        "match_id": match_id,
        "sender_id": "chat-outsider",
        "receiver_id": "chat-bob",
        "content": "Must not be exposed",
        "created_at": "not-a-timestamp",
        "updated_at": "not-a-timestamp",
        "is_read": "false",
        "read_at": "",
    })

    first = sent_messages[0]
    assert first["sender_id"] == "chat-alice"
    assert first["receiver_id"] == "chat-bob"
    assert first["is_read"] is False
    assert first["read_at"] is None
    assert first["created_at"]
    assert first["updated_at"]
    assert len({message["id"] for message in sent_messages}) == len(sent_messages)

    recent_page = client.get(
        f"/matches/{match_id}/messages?limit=2&offset=0", headers=bob
    ).json()
    older_page = client.get(
        f"/matches/{match_id}/messages?limit=2&offset=2", headers=bob
    ).json()
    assert [message["content"] for message in recent_page["items"]] == ["Second", "Third"]
    assert all(message["id"] != "malformed-message" for message in recent_page["items"])
    assert recent_page["has_more"] is True
    assert [message["content"] for message in older_page["items"]] == ["First"]
    assert older_page["has_more"] is False
    assert [message["created_at"] for message in recent_page["items"]] == sorted(
        message["created_at"] for message in recent_page["items"]
    )

    conversations = client.get("/matches", headers=bob).json()
    assert conversations[0]["other_user"]["id"] == "chat-alice"
    assert "bio" not in conversations[0]["other_user"]
    assert "date_of_birth" not in conversations[0]["other_user"]
    assert conversations[0]["last_message"]["content"] == "Third"
    assert conversations[0]["unread_count"] == 3

    reply = client.post(
        f"/matches/{match_id}/messages", headers=bob, json={"content": "Reply"}
    ).json()
    assert reply["sender_id"] == "chat-bob"
    assert reply["receiver_id"] == "chat-alice"
    assert client.get("/matches", headers=alice).json()[0]["unread_count"] == 1

    marked_by_alice = client.patch(f"/matches/{match_id}/messages/read", headers=alice)
    assert marked_by_alice.json() == {"updated_count": 1}
    assert client.patch(f"/matches/{match_id}/messages/read", headers=alice).json() == {
        "updated_count": 0
    }

    alice_messages = client.get(
        f"/matches/{match_id}/messages?limit=10", headers=alice
    ).json()["items"]
    assert all(not message["is_read"] for message in alice_messages if message["sender_id"] == "chat-alice")
    assert next(message for message in alice_messages if message["id"] == reply["id"])["is_read"]

    marked_by_bob = client.patch(f"/matches/{match_id}/messages/read", headers=bob)
    assert marked_by_bob.json() == {"updated_count": 3}
    assert client.get("/matches", headers=bob).json()[0]["unread_count"] == 0

    assert client.get(
        f"/matches/{outsider_match['id']}/messages", headers=outsider
    ).status_code == 200

def test_message_flow_in_match():
    repo = CSVRepository()
    sender_id = "user-a"
    receiver_id = "user-b"

    match = repo.create_match(sender_id, receiver_id)
    match_id = match["id"]

    message = chat_service.send_message(match_id, sender_id, "Hi there!")
    assert message["content"] == "Hi there!"

    messages = chat_service.get_messages_for_match(match_id, sender_id)
    assert any(item["content"] == "Hi there!" for item in messages)


def test_message_flow_rejects_non_member():
    repo = CSVRepository()
    match = repo.create_match("user-a", "user-b")

    try:
        chat_service.send_message(match["id"], "user-c", "Hi there!")
    except ValueError as error:
        assert str(error) == "User is not a member of this match"
    else:
        raise AssertionError("Expected non-member message to be rejected")


def test_block_and_report_and_unmatch():
    repo = CSVRepository()
    blocker_id = "user-blocker"
    blocked_id = "user-blocked"
    unrelated_a = "user-unrelated-a"
    unrelated_b = "user-unrelated-b"

    repo.create_match(blocker_id, blocked_id)
    unrelated_match = repo.create_match(unrelated_a, unrelated_b)

    block = safety_service.block_user(blocker_id, blocked_id)
    assert block["blocker_id"] == blocker_id
    assert block["blocked_id"] == blocked_id

    report = safety_service.report_user(blocker_id, blocked_id, "spam")
    assert report["reported_id"] == blocked_id
    assert report["reason"] == "spam"

    unmatch = safety_service.unmatch_users(blocker_id, blocked_id)
    assert unmatch["status"] == "unmatched"
    assert repo.get_user_matches(blocker_id) == []
    assert repo.get_user_matches(unrelated_a) == [unrelated_match]
