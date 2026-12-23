import logging

from app.rag.document_validator import validate_document
from app.rag.document_loader import load_document
from app.rag.text_cleaner import clean_documents
from app.rag.text_splitter import split_documents
from app.rag.metadata import generate_document_id, enrich_metadata
from app.rag.deduplication import calculate_file_hash
from app.rag.indexer import index_documents
from app.db.database import initialize_database
from app.rag.sparse_indexer import index_sparse_documents
from app.db.document_repository import (
    register_document,
    get_document_by_hash,
    mark_document_indexed,
    mark_document_failed,
    retry_failed_document
)

logger = logging.getLogger(__name__)


def ingest_document(file_path: str, department: str) -> dict:

    logger.info("Starting document ingestion")

    if not department.strip():
        raise ValueError("Department cannot be empty")

    department = department.strip()

    # Step 1: Validate document
    path = validate_document(file_path)

    # Step 2: Calculate file hash
    file_hash = calculate_file_hash(str(path))

    # Step 3: Generate document ID
    document_id = generate_document_id()

    # Step 4: Register document in SQLite
    is_registered = register_document(
        document_id=document_id,
        file_name=path.name,
        file_hash=file_hash,
        department=department
    )

    # Step 5: Handle existing documents
    if not is_registered:

        existing_document = get_document_by_hash(
            file_hash,
            department
        )

        if existing_document is None:
            raise RuntimeError("Existing document record not found")

        document_id = existing_document["document_id"]

        status = existing_document["status"]

        if status == "indexed":

            logger.info("Duplicate document detected")

            return {
                "document_id": document_id,
                "file_name": path.name,
                "status": "duplicate",
                "total_chunks": existing_document["total_chunks"]
            }

        if status == "processing":

            return {
                "document_id": document_id,
                "status": "processing"
            }

        if status == "failed":

            if not retry_failed_document(document_id):
                return {
                    "document_id": document_id,
                    "status": "processing"
                }

            logger.info("Retrying previously failed document")

    try:

        # Step 6: Load document
        documents = load_document(str(path))

        # Step 7: Clean documents
        cleaned_documents = clean_documents(documents)

        # Step 8: Generate chunks
        chunks = split_documents(cleaned_documents)

        # Step 9: Enrich metadata
        enriched_chunks = enrich_metadata(
            chunks=chunks,
            document_id=document_id,
            file_path=str(path),
            department=department
        )

        # Step 10: Attach file hash
        for chunk in enriched_chunks:
            chunk.metadata["file_hash"] = file_hash

        # Step 11: Dense indexing using Pinecone
        stored_ids = index_documents(enriched_chunks)

        # Step 12: Sparse indexing using SQLite FTS5
        sparse_count = index_sparse_documents(enriched_chunks)

        # Step 13: Verify indexing counts
        if len(stored_ids) != sparse_count:
            raise RuntimeError("Dense and sparse indexing count mismatch")

        # Step 14: Update document status
        mark_document_indexed(
            document_id=document_id,
            total_chunks=len(stored_ids)
        )

        logger.info("Document ingestion completed successfully")

        return {
            "document_id": document_id,
            "file_name": path.name,
            "file_hash": file_hash,
            "department": department,
            "total_documents": len(documents),
            "total_chunks": len(stored_ids),
            "status": "success"
        }

    except Exception:

        logger.exception("Document ingestion failed")

        mark_document_failed(document_id)

        raise


if __name__ == "__main__":

    from app.core.logger import setup_logging

    setup_logging()

    initialize_database()

    result = ingest_document(
        file_path="uploads/it_policy.txt",
        department="IT"
    )

    print(result)