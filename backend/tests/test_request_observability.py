import logging

from fastapi.testclient import TestClient

from app.main import app, rate_limit_lock, rate_limit_requests


def test_request_has_generated_id_and_structured_log(caplog):
    client = TestClient(app)

    with caplog.at_level(logging.INFO, logger="datingapp.requests"):
        response = client.get("/health")

    request_id = response.headers["X-Request-ID"]
    assert len(request_id) == 32
    assert all(character in "0123456789abcdef" for character in request_id)

    record = next(
        entry
        for entry in caplog.records
        if entry.name == "datingapp.requests"
    )
    assert record.request_id == request_id
    assert record.http_method == "GET"
    assert record.status_code == 200
    assert record.duration_ms >= 0


def test_auth_register_is_rate_limited():
    with rate_limit_lock:
        rate_limit_requests.clear()

    client = TestClient(app)

    for _ in range(10):
        response = client.post(
            "/auth/register",
            json={"email": "rate-limit@example.com", "password": "BetaTest!Password123"},
        )
        assert response.status_code in {201, 409}

    blocked = client.post(
        "/auth/register",
        json={"email": "rate-limit-2@example.com", "password": "BetaTest!Password123"},
    )
    assert blocked.status_code == 429
    assert blocked.headers["Retry-After"] == "60"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert response.headers["X-Frame-Options"] == "DENY"
