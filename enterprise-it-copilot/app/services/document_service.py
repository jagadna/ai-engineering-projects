import logging

from app.db.document_repository import (
    get_document_by_id,
    delete_document_records
)

from app.rag.indexer import delete_document_vectors


logger = logging.getLogger(__name__)


def delete_document(
    document_id: str,
    department: str
) -> dict:

    logger.info(
        "Starting document deletion: %s",
        document_id
    )

    # Step 1: Fetch document details
    document = get_document_by_id(
        document_id=document_id,
        department=department
    )

    # Step 2: Validate document existence
    if document is None:
        raise FileNotFoundError("Document not found")

    # Step 3: Check document status
    if document["status"] == "processing":
        raise ValueError(
            "Cannot delete a document currently being processed"
        )

    # Step 4: Delete Pinecone vectors
    delete_document_vectors(
        document_id=document["document_id"],
        department=document["department"]
    )

    # Step 5: Delete SQLite records
    delete_document_records(
        document_id=document["document_id"],
        department=document["department"]
    )

    logger.info(
        "Document deletion completed: %s",
        document_id
    )

    # Step 6: Return deletion result
    return {
        "document_id": document["document_id"],
        "file_name": document["file_name"],
        "department": document["department"],
        "status": "deleted"
    }