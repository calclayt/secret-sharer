import os
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

import pytest

from secret_sharer.crypto import encrypt, generate_token, hash_token
from secret_sharer.storage import save_secret, take_secret


def test_secret_can_be_revealed_only_once(client):
    created = client.post("/api/secrets", json={"secret": "my-password"})
    body = {"token": created.json()["token"]}

    first = client.post("/api/secrets/reveal", json=body)
    second = client.post("/api/secrets/reveal", json=body)

    assert first.status_code == 200
    assert first.json() == {"secret": "my-password"}
    assert second.status_code == 404


def test_unknown_token_returns_404(client):
    response = client.post("/api/secrets/reveal", json={"token": generate_token()})

    assert response.status_code == 404


def test_expired_secret_returns_404(client, conn):
    token = generate_token()
    expires_at = datetime.now(UTC) - timedelta(hours=1)
    save_secret(conn, hash_token(token), encrypt("my-password", token), expires_at)

    response = client.post("/api/secrets/reveal", json={"token": token})

    assert response.status_code == 404


def test_only_one_simultaneous_reveal_wins(two_conns):
    first, second = two_conns
    token_hash = os.urandom(32)
    save_secret(first, token_hash, b"encrypted", datetime.now(UTC) + timedelta(hours=1))
    first.commit()

    with ThreadPoolExecutor() as pool:
        assert take_secret(first, token_hash) == b"encrypted"

        waiting = pool.submit(take_secret, second, token_hash)
        with pytest.raises(TimeoutError):
            waiting.result(timeout=0.5)

        first.commit()
        assert waiting.result(timeout=5) is None
