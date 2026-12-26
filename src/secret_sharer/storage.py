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
