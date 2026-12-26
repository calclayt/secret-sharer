from datetime import UTC, datetime, timedelta

import pytest
from psycopg.errors import UniqueViolation

from secret_sharer.storage import delete_expired, save_secret


def test_save_secret_stores_row(conn):
    token_hash = b"h" * 32
    expires_at = datetime.now(UTC) + timedelta(hours=1)

    save_secret(conn, token_hash, b"encrypted", expires_at)

    row = conn.execute(
        "SELECT ciphertext, expires_at FROM secrets WHERE token_hash = %s",
        (token_hash,),
    ).fetchone()
    assert row == (b"encrypted", expires_at)


def test_save_same_token_hash_twice(conn):
    token_hash = b"h" * 32
    expires_at = datetime.now(UTC) + timedelta(hours=1)

    save_secret(conn, token_hash, b"first", expires_at)

    with pytest.raises(UniqueViolation):
        save_secret(conn, token_hash, b"second", expires_at)


def test_delete_expired_keeps_unexpired(conn):
    expired_hash = b"e" * 32
    unexpired_hash = b"u" * 32
    now = datetime.now(UTC)
    save_secret(conn, expired_hash, b"expired", now - timedelta(hours=1))
    save_secret(conn, unexpired_hash, b"unexpired", now + timedelta(hours=1))

    delete_expired(conn)

    rows = conn.execute(
        "SELECT token_hash FROM secrets WHERE token_hash IN (%s, %s)",
        (expired_hash, unexpired_hash),
    ).fetchall()
    assert rows == [(unexpired_hash,)]
