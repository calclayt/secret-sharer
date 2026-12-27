def test_loading_reveal_page_does_not_use_up_secret(client):
    created = client.post("/api/secrets", json={"secret": "my-password"})

    page = client.get("/s")
    revealed = client.post(
        "/api/secrets/reveal", json={"token": created.json()["token"]}
    )

    assert page.status_code == 200
    assert revealed.status_code == 200


def test_create_page_returns_html(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")


def test_create_page_has_content_security_policy(client):
    response = client.get("/")

    assert "default-src 'self'" in response.headers["Content-Security-Policy"]
