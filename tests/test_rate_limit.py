from secret_sharer.main import create_limiter
from secret_sharer.rate_limit import RateLimiter


def test_blocks_over_limit_until_window_ends():
    now = 0.0
    limiter = RateLimiter(limit=2, window_seconds=60, clock=lambda: now)

    assert limiter.allow("a")
    assert limiter.allow("a")
    assert not limiter.allow("a")

    now = 60.0
    assert limiter.allow("a")


def test_keys_are_limited_separately():
    limiter = RateLimiter(limit=1, clock=lambda: 0.0)

    assert limiter.allow("a")
    assert not limiter.allow("a")
    assert limiter.allow("b")


def test_create_returns_429_over_limit(client):
    for _ in range(create_limiter.limit):
        response = client.post("/api/secrets", json={"secret": "my-password"})
        assert response.status_code == 201

    response = client.post("/api/secrets", json={"secret": "my-password"})

    assert response.status_code == 429
    assert response.headers["Retry-After"] == str(create_limiter.window_seconds)


def test_configured_header_limits_addresses_separately(client, monkeypatch):
    monkeypatch.setenv("CLIENT_IP_HEADER", "CF-Connecting-IP")

    def create(ip):
        return client.post(
            "/api/secrets",
            json={"secret": "my-password"},
            headers={"CF-Connecting-IP": ip},
        )

    for _ in range(create_limiter.limit):
        assert create("203.0.113.1").status_code == 201

    assert create("203.0.113.1").status_code == 429
    assert create("203.0.113.2").status_code == 201


def test_header_is_ignored_when_not_configured(client, monkeypatch):
    monkeypatch.delenv("CLIENT_IP_HEADER", raising=False)

    def create(ip):
        return client.post(
            "/api/secrets",
            json={"secret": "my-password"},
            headers={"CF-Connecting-IP": ip},
        )

    for i in range(create_limiter.limit):
        assert create(f"203.0.113.{i}").status_code == 201

    assert create("203.0.113.200").status_code == 429
