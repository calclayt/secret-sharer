from datetime import datetime

from psycopg import Connection


def save_secret(
    conn: Connection, token_hash: bytes, ciphertext: bytes, expires_at: datetime
) -> None:
    conn.execute(
        """
        INSERT INTO secrets (token_hash, ciphertext, expires_at)
        VALUES (%s, %s, %s)
        """,
        (token_hash, ciphertext, expires_at),
    )


def take_secret(conn: Connection, token_hash: bytes) -> bytes | None:
    row = conn.execute(
        """
        DELETE FROM secrets
        WHERE token_hash = %s AND expires_at > now()
        RETURNING ciphertext
        """,
        (token_hash,),
    ).fetchone()
    return row[0] if row else None


def delete_expired(conn: Connection) -> int:
    deleted = conn.execute(
        """
        DELETE FROM secrets
        WHERE expires_at <= now()
        """
    ).rowcount
    return deleted
