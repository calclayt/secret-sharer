import logging
import os

import psycopg

from secret_sharer.storage import delete_expired

logger = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        deleted = delete_expired(conn)
    logger.info("Deleted %d expired secrets", deleted)


if __name__ == "__main__":
    main()
