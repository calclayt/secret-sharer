import logging
import os
from importlib.resources import files

import psycopg

logger = logging.getLogger(__name__)

SCHEMA = files("secret_sharer").joinpath("schema.sql").read_bytes()


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute(SCHEMA)
    logger.info("Database ready")


if __name__ == "__main__":
    main()
