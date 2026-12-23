import logging
import sqlite3

from contextlib import closing
from pathlib import Path


logger = logging.getLogger(__name__)


DATABASE_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "copilot.db"
)


def get_connection() -> sqlite3.Connection:

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database() -> None:

    with closing(get_connection()) as connection:

        with connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    document_id TEXT PRIMARY KEY,
                    file_name TEXT NOT NULL,
                    file_hash TEXT NOT NULL,
                    department TEXT NOT NULL COLLATE NOCASE,
                    status TEXT NOT NULL DEFAULT 'processing'
                        CHECK (status IN ('processing', 'indexed', 'failed')),
                    total_chunks INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                    UNIQUE(department, file_hash)
                )
            """)
            connection.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts
                USING fts5(
                    chunk_id UNINDEXED,
                    document_id UNINDEXED,
                    department UNINDEXED,
                    metadata UNINDEXED,
                    content,
                    tokenize = "unicode61 tokenchars '-_'"
                )
            """)

    logger.info("Database and FTS5 index initialized successfully")


if __name__ == "__main__":

    from app.core.logger import setup_logging

    setup_logging()

    initialize_database()