import logging

from contextlib import closing

from app.db.database import get_connection


logger = logging.getLogger(__name__)


def register_document(
    document_id: str,
    file_name: str,
    file_hash: str,
    department: str
) -> bool:

    with closing(get_connection()) as connection:

        with connection:

            cursor = connection.execute(
                """
                INSERT INTO documents (
                    document_id,
                    file_name,
                    file_hash,
                    department,
                    status
                )
                VALUES (?, ?, ?, ?, 'processing')
                ON CONFLICT(department, file_hash)
                DO NOTHING
                """,
                (
                    document_id,
                    file_name,
                    file_hash,
                    department.strip()
                )
            )

            return cursor.rowcount == 1


def get_document_by_hash(
    file_hash: str,
    department: str
) -> dict | None:

    with closing(get_connection()) as connection:

        cursor = connection.execute(
            """
            SELECT *
            FROM documents
            WHERE file_hash = ?
            AND department = ?
            """,
            (file_hash, department.strip())
        )

        row = cursor.fetchone()

        return dict(row) if row else None

def mark_document_indexed(
    document_id: str,
    total_chunks: int
) -> None:

    with closing(get_connection()) as connection:

        with connection:

            connection.execute(
                """
                UPDATE documents
                SET status = 'indexed',
                    total_chunks = ?
                WHERE document_id = ?
                """,
                (total_chunks, document_id)
            )

def mark_document_failed(document_id: str) -> None:

    with closing(get_connection()) as connection:

        with connection:

            connection.execute(
                """
                UPDATE documents
                SET status = 'failed'
                WHERE document_id = ?
                """,
                (document_id,)
            )

def retry_failed_document(document_id: str) -> bool:

    with closing(get_connection()) as connection:

        with connection:

            cursor = connection.execute(
                """
                UPDATE documents
                SET status = 'processing'
                WHERE document_id = ?
                AND status = 'failed'
                """,
                (document_id,)
            )

            return cursor.rowcount == 1

def list_documents(
    department: str,
    limit: int = 20,
    offset: int = 0
) -> list[dict]:

    logger.info("Fetching documents from SQLite")

    with closing(get_connection()) as connection:

        cursor = connection.execute(
            """
            SELECT
                document_id,
                file_name,
                department,
                status,
                total_chunks,
                created_at
            FROM documents
            WHERE department = ?
            ORDER BY created_at DESC, document_id DESC
            LIMIT ? OFFSET ?
            """,
            (department.strip(), limit, offset)
        )

        rows = cursor.fetchall()

        return [dict(row) for row in rows]

def get_document_by_id(
    document_id: str,
    department: str
) -> dict | None:

    logger.info("Fetching document by ID")

    with closing(get_connection()) as connection:

        cursor = connection.execute(
            """
            SELECT
                document_id,
                file_name,
                department,
                status,
                total_chunks,
                created_at
            FROM documents
            WHERE document_id = ?
            AND department = ?
            """,
            (document_id, department.strip())
        )

        row = cursor.fetchone()

        return dict(row) if row else None

def delete_document_records(
    document_id: str,
    department: str
) -> bool:

    logger.info(
        "Deleting SQLite records for document: %s",
        document_id
    )

    with closing(get_connection()) as connection:

        with connection:

            # Delete sparse index chunks
            connection.execute(
                """
                DELETE FROM chunks_fts
                WHERE document_id = ?
                AND department = ? COLLATE NOCASE
                """,
                (document_id, department.strip())
            )

            # Delete document registry record
            cursor = connection.execute(
                """
                DELETE FROM documents
                WHERE document_id = ?
                AND department = ?
                """,
                (document_id, department.strip())
            )

            if cursor.rowcount != 1:
                raise RuntimeError(
                    "Document registry deletion failed"
                )

        logger.info("SQLite records deleted successfully")

        return True