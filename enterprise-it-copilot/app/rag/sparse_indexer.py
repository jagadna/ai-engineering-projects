import json
import logging

from contextlib import closing
from langchain_core.documents import Document

from app.db.database import get_connection


logger = logging.getLogger(__name__)


def index_sparse_documents(chunks: list[Document]) -> int:

    if not chunks:
        raise ValueError("No chunks provided for sparse indexing")

    document_id = chunks[0].metadata["document_id"]

    records = []

    for chunk in chunks:

        if chunk.metadata["document_id"] != document_id:
            raise ValueError("All chunks must belong to the same document")

        record = (
            chunk.metadata["chunk_id"],
            document_id,
            chunk.metadata["department"],
            json.dumps(chunk.metadata),
            chunk.page_content
        )

        records.append(record)

    # Validate unique chunk IDs
    if len({record[0] for record in records}) != len(records):
        raise ValueError("Duplicate chunk IDs detected")

    with closing(get_connection()) as connection:

        with connection:

            # Remove previously indexed chunks for this document
            connection.execute(
                """
                DELETE FROM chunks_fts
                WHERE document_id = ?
                """,
                (document_id,)
            )

            # Insert all chunks
            connection.executemany(
                """
                INSERT INTO chunks_fts (
                    chunk_id,
                    document_id,
                    department,
                    metadata,
                    content
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                records
            )

    logger.info("Indexed %d chunks into FTS5", len(records))

    return len(records)