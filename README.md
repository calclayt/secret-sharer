# Secret Sharer

Share a password or note through a link that works once, then is gone.

> Status: in development

## Problem

Passwords sent by email or chat stay in message history indefinitely. Secret
Sharer replaces the password with a link. The first reveal deletes the secret,
and unopened secrets expire.

## Features (v1)

- Create a secret of up to 10,000 characters
- Choose an expiry: 1 hour, 1 day (default) or 7 days
- Reveal a secret exactly once, after clicking a button
- See the same "not available" message for used, expired and invalid links

**Not in v1:** user accounts, file uploads, email notifications, extra
passphrases, browser-side encryption.

## API

| Method and path | Purpose | Success | Errors |
|---|---|---|---|
| `POST /api/secrets` | Store a secret and return its token | 201 | 422, 429 |
| `POST /api/secrets/reveal` | Return a secret and delete it | 200 | 404, 422, 429 |
| `GET /health` | Report that the app is running | 200 | |

Pages: `GET /` has the create form. `GET /s#<token>` has the reveal button.

## Data model

One table, `secrets`:

| Column | Type | Notes |
|---|---|---|
| `token_hash` | `BYTEA` | Primary key, SHA-256 of the token |
| `ciphertext` | `BYTEA` | Encrypted secret |
| `created_at` | `TIMESTAMPTZ` | |
| `expires_at` | `TIMESTAMPTZ` | Indexed for cleanup |

## How it works

1. The server generates a random 256-bit token.
2. It encrypts the secret, using the token as the key.
3. It stores the ciphertext and a hash of the token, never the token itself.
4. The link holds the token after `#`. Browsers do not send that part of a URL
   when they load a page.
5. On reveal, the page sends the token in a POST body. The server deletes the
   row, decrypts the ciphertext and returns the secret.

## Security

| Risk | Mitigation |
|---|---|
| The database leaks | It holds only ciphertext and token hashes |
| Two people reveal at once | One atomic `DELETE ... RETURNING` query |
| A chat app's link preview uses up the secret | Loading the page reveals nothing; a click is required |
| Tokens appear in server logs | Tokens travel in the URL fragment and POST body, which are not logged |
| Guessing or flooding | 256-bit random tokens, rate limits, size limits |
| A secret contains HTML or scripts | It is displayed as text, never as HTML |

**Known limits:** the server briefly sees the plaintext. Anyone who gets the
link first can open it. If the connection drops during a reveal, the secret is
lost.

## Stack

Python, FastAPI, PostgreSQL, pytest, Ruff, Docker, GitHub Actions

## Milestones

- [ ] Project setup, health check and first test
- [ ] Encryption module with unit tests
- [ ] Database and create endpoint
- [ ] Reveal endpoint, including a concurrency test
- [ ] Web pages
- [ ] Rate limiting, logging and expired-secret cleanup
- [ ] Docker and continuous integration
- [ ] Deployment and final README
