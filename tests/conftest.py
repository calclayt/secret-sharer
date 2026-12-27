import os
from importlib.resources import files

import psycopg
import pytest
from fastapi.testclient import TestClient

from secret_sharer.database import get_conn
from secret_sharer.main import app, create_limiter, reveal_limiter

DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql://secret_sharer:local-dev-only@127.0.0.1:5433/secret_sharer",
)
SCHEMA = files("secret_sharer").joinpath("schema.sql").read_bytes()


@pytest.fixture
def conn():
    with psycopg.connect(DATABASE_URL) as connection:
        connection.execute(SCHEMA)
        yield connection
        connection.rollback()


@pytest.fixture
def client(conn):
    create_limiter.reset()
    reveal_limiter.reset()
    app.dependency_overrides[get_conn] = lambda: conn
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def two_conns():
    with (
        psycopg.connect(DATABASE_URL) as first,
        psycopg.connect(DATABASE_URL) as second,
    ):
        first.execute(SCHEMA)
        first.commit()
        yield first, second
