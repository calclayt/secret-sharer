from datetime import UTC, datetime, timedelta

from fastapi import FastAPI, HTTPException

from secret_sharer.crypto import decrypt, encrypt, generate_token, hash_token
from secret_sharer.database import DbConn
from secret_sharer.schemas import (
    CreateSecretRequest,
    CreateSecretResponse,
    RevealSecretRequest,
    RevealSecretResponse,
)
from secret_sharer.storage import save_secret, take_secret

app = FastAPI()

EXPIRY = {
    "1h": timedelta(hours=1),
    "1d": timedelta(days=1),
    "7d": timedelta(days=7),
}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/secrets", status_code=201)
def create_secret(body: CreateSecretRequest, conn: DbConn) -> CreateSecretResponse:
    token = generate_token()
    ciphertext = encrypt(body.secret, token)
    expires_at = datetime.now(UTC) + EXPIRY[body.expires_in]
    save_secret(conn, hash_token(token), ciphertext, expires_at)
    return CreateSecretResponse(token=token, expires_at=expires_at)


@app.post("/api/secrets/reveal")
def reveal_secret(body: RevealSecretRequest, conn: DbConn) -> RevealSecretResponse:
    ciphertext = take_secret(conn, hash_token(body.token))
    if ciphertext is None:
        raise HTTPException(
            status_code=404,
            detail="This secret was already viewed, has expired, or never existed.",
        )
    return RevealSecretResponse(secret=decrypt(ciphertext, body.token))
