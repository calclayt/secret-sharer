import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from secret_sharer.crypto import decrypt, encrypt, generate_token, hash_token
from secret_sharer.database import DbConn
from secret_sharer.rate_limit import RateLimiter
from secret_sharer.schemas import (
    CreateSecretRequest,
    CreateSecretResponse,
    RevealSecretRequest,
    RevealSecretResponse,
)
from secret_sharer.storage import save_secret, take_secret

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

STATIC_DIR = Path(__file__).parent / "static"

EXPIRY = {
    "1h": timedelta(hours=1),
    "1d": timedelta(days=1),
    "7d": timedelta(days=7),
}

app = FastAPI()
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    if request.url.path != "/docs":
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; base-uri 'none'; "
            "form-action 'self'; frame-ancestors 'none'"
        )
    return response


create_limiter = RateLimiter(limit=20)
reveal_limiter = RateLimiter(limit=30)


@app.get("/", include_in_schema=False)
def create_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/s", include_in_schema=False)
def reveal_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "reveal.html")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/secrets", status_code=201, dependencies=[Depends(create_limiter)])
def create_secret(body: CreateSecretRequest, conn: DbConn) -> CreateSecretResponse:
    token = generate_token()
    ciphertext = encrypt(body.secret, token)
    expires_at = datetime.now(UTC) + EXPIRY[body.expires_in]
    save_secret(conn, hash_token(token), ciphertext, expires_at)
    logger.info("Secret created")
    return CreateSecretResponse(token=token, expires_at=expires_at)


@app.post("/api/secrets/reveal", dependencies=[Depends(reveal_limiter)])
def reveal_secret(body: RevealSecretRequest, conn: DbConn) -> RevealSecretResponse:
    ciphertext = take_secret(conn, hash_token(body.token))
    if ciphertext is None:
        logger.info("Secret reveal failed: not found or expired")
        raise HTTPException(
            status_code=404,
            detail="This secret was already viewed, has expired, or never existed.",
        )
    secret = decrypt(ciphertext, body.token)
    logger.info("Secret revealed")
    return RevealSecretResponse(secret=secret)
