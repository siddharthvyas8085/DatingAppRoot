from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def _register_and_login(email: str) -> tuple[str, str]:
    password = "BetaTest!Password123"
    register_response = client.post(
        "/auth/register",
        json={"email": email, "password": password},
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200

    login = login_response.json()
    return login["id"], login["access_token"]


def _headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_two_user_beta_flow():
    user_a_id, token_a = _register_and_login("beta.user.a@example.com")
    user_b_id, token_b = _register_and_login("beta.user.b@example.com")

    profile_a = client.post(
        "/profiles",
        headers=_headers(token_a),
        json={"name": "Asha", "gender": "Woman", "city": "Pune"},
    )
    profile_b = client.post(
        "/profiles",
        headers=_headers(token_b),
        json={"name": "Arjun", "gender": "Man", "city": "Mumbai"},
    )
    assert profile_a.status_code == 201
    assert profile_b.status_code == 201

    me_response = client.get("/auth/me", headers=_headers(token_a))
    assert me_response.status_code == 200
    assert me_response.json()["id"] == user_a_id

    like_a = client.post(
        f"/matches/like/{user_b_id}",
        headers=_headers(token_a),
    )
    assert like_a.status_code == 200

    like_b = client.post(
        f"/matches/like/{user_a_id}",
        headers=_headers(token_b),
    )
    assert like_b.status_code == 200

    matches_response = client.get("/matches", headers=_headers(token_a))
    assert matches_response.status_code == 200
    matches = matches_response.json()
    assert len(matches) == 1

    match_id = matches[0]["id"]
    send_response = client.post(
        "/chat/messages",
        headers=_headers(token_a),
        json={"match_id": match_id, "content": "Hello from beta test A"},
    )
    assert send_response.status_code == 201

    messages_response = client.get(
        f"/chat/messages/{match_id}",
        headers=_headers(token_b),
    )
    assert messages_response.status_code == 200
    assert any(
        message["content"] == "Hello from beta test A"
        for message in messages_response.json()
    )

    send_v2_response = client.post(
        f"/matches/{match_id}/messages",
        headers=_headers(token_a),
        json={"content": "Hello through the match conversation API"},
    )
    assert send_v2_response.status_code == 201
    assert send_v2_response.json()["sender_id"] == user_a_id
    assert send_v2_response.json()["receiver_id"] == user_b_id

    conversation = client.get("/matches", headers=_headers(token_b)).json()[0]
    assert conversation["other_user"]["id"] == user_a_id
    assert conversation["other_user"]["name"] == "Asha"
    assert conversation["last_message"]["content"] == "Hello through the match conversation API"
    assert conversation["unread_count"] == 2

    paged_messages = client.get(
        f"/matches/{match_id}/messages?limit=10",
        headers=_headers(token_b),
    )
    assert paged_messages.status_code == 200
    assert [message["content"] for message in paged_messages.json()["items"]] == [
        "Hello from beta test A",
        "Hello through the match conversation API",
    ]

    read_response = client.patch(
        f"/matches/{match_id}/messages/read",
        headers=_headers(token_b),
    )
    assert read_response.status_code == 200
    assert read_response.json() == {"updated_count": 2}
    assert client.get("/matches", headers=_headers(token_b)).json()[0]["unread_count"] == 0

    reply_response = client.post(
        f"/matches/{match_id}/messages",
        headers=_headers(token_b),
        json={"content": "Reply from user B"},
    )
    assert reply_response.status_code == 201
    assert reply_response.json()["receiver_id"] == user_a_id
    received_reply = client.get(
        f"/matches/{match_id}/messages?limit=10",
        headers=_headers(token_a),
    ).json()
    assert received_reply["items"][-1]["content"] == "Reply from user B"
    assert client.get("/matches", headers=_headers(token_a)).json()[0]["unread_count"] == 1

    outsider_register = client.post(
        "/auth/register",
        json={"email": "beta.outsider@example.com", "password": "BetaTest!Password123"},
    )
    assert outsider_register.status_code == 201
    outsider_login = client.post(
        "/auth/login",
        json={"email": "beta.outsider@example.com", "password": "BetaTest!Password123"},
    )
    outsider_token = outsider_login.json()["access_token"]

    outsider_message = client.post(
        "/chat/messages",
        headers=_headers(outsider_token),
        json={"match_id": match_id, "content": "Not authorized"},
    )
    assert outsider_message.status_code == 400

    outsider_conversation = client.get(
        f"/matches/{match_id}/messages",
        headers=_headers(outsider_token),
    )
    assert outsider_conversation.status_code == 404

    report_response = client.post(
        "/safety/report",
        headers=_headers(token_a),
        json={"user_id": user_b_id, "reason": "beta test report"},
    )
    assert report_response.status_code == 201

    block_response = client.post(
        "/safety/block",
        headers=_headers(token_a),
        json={"user_id": user_b_id},
    )
    assert block_response.status_code == 201

    unmatch_response = client.post(
        "/safety/unmatch",
        headers=_headers(token_a),
        json={"user_id": user_b_id},
    )
    assert unmatch_response.status_code == 200

    remaining_matches = client.get("/matches", headers=_headers(token_a))
    assert remaining_matches.status_code == 200
    assert remaining_matches.json() == []
    revoked_messages = client.get(
        f"/matches/{match_id}/messages",
        headers=_headers(token_a),
    )
    assert revoked_messages.status_code == 404
