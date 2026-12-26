from datetime import UTC, datetime, timedelta

import pytest

from secret_sharer.crypto import decrypt, hash_token


def test_create_secret_stores_encrypted_secret(client, conn):
    response = client.post("/api/secrets", json={"secret": "my-password"})

    assert response.status_code == 201
    token = response.json()["token"]
    row = conn.execute(
        "SELECT ciphertext FROM secrets WHERE token_hash = %s",
        (hash_token(token),),
    ).fetchone()
    assert row is not None
    assert decrypt(row[0], token) == "my-password"


def test_empty_secret_is_rejected(client):
    response = client.post("/api/secrets", json={"secret": ""})

    assert response.status_code == 422


def test_too_long_secret_is_rejected(client):
    response = client.post("/api/secrets", json={"secret": "a" * 10_001})

    assert response.status_code == 422


def test_unknown_expires_in_is_rejected(client):
    response = client.post(
        "/api/secrets", json={"secret": "my-password", "expires_in": "2h"}
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("expires_in", "duration"),
    [
        ("1h", timedelta(hours=1)),
        ("1d", timedelta(days=1)),
        ("7d", timedelta(days=7)),
    ],
)
def test_expires_at_matches_expires_in(client, conn, expires_in, duration):
    before = datetime.now(UTC)
    response = client.post(
        "/api/secrets", json={"secret": "my-password", "expires_in": expires_in}
    )
    after = datetime.now(UTC)

    assert response.status_code == 201
    body = response.json()
    expires_at = datetime.fromisoformat(body["expires_at"])
    assert before + duration <= expires_at <= after + duration

    row = conn.execute(
        "SELECT expires_at FROM secrets WHERE token_hash = %s",
        (hash_token(body["token"]),),
    ).fetchone()
    assert row == (expires_at,)
