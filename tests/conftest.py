import os
from importlib.resources import files

import psycopg
import pytest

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