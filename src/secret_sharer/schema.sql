CREATE TABLE IF NOT EXISTS secrets (
    token_hash BYTEA PRIMARY KEY,
    ciphertext BYTEA NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS secrets_expires_at_idx ON secrets (expires_at);