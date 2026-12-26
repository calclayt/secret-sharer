import logging


def test_logs_events_without_sensitive_data(client, caplog):
    caplog.set_level(logging.INFO)

    created = client.post("/api/secrets", json={"secret": "my-password"})
    token = created.json()["token"]
    client.post("/api/secrets/reveal", json={"token": token})

    assert "Secret created" in caplog.text
    assert "Secret revealed" in caplog.text
    assert "my-password" not in caplog.text
    assert token not in caplog.text
