import os
from collections.abc import Iterator
from typing import Annotated

import psycopg
from fastapi import Depends
from psycopg import Connection


def get_conn() -> Iterator[Connection]:
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        yield conn


DbConn = Annotated[Connection, Depends(get_conn, scope="function")]
