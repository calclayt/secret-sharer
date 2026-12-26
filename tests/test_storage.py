from datetime import UTC, datetime, timedelta

import pytest
from psycopg.errors import UniqueViolation

from secret_sharer.storage import save_secret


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
