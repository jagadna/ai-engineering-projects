import logging
import uuid

from datetime import datetime, timezone
from pathlib import Path

from langchain_core.documents import Document


logger = logging.getLogger(__name__)


def generate_document_id() -> str:
    """Generate a unique document identifier."""

    return str(uuid.uuid4())


def generate_chunk_id(document_id: str, chunk_index: int) -> str:
    """Generate a unique chunk identifier within a document."""

    if not document_id.strip():
        raise ValueError("Document ID cannot be empty")

    if chunk_index < 0:
        raise ValueError("Chunk index cannot be negative")

    return f"{document_id}_chunk_{chunk_index}"



def enrich_metadata(
    chunks: list[Document],
    document_id: str,
    file_path: str,
    department: str
) -> list[Document]:

    if not chunks:
        raise ValueError("No chunks provided for metadata enrichment")

    if not department.strip():
        raise ValueError("Department cannot be empty")

    path = Path(file_path)

    total_chunks = len(chunks)

    # Generate a common UTC timestamp
    ingested_at = datetime.now(timezone.utc).isoformat()

    enriched_chunks = []

    logger.info("Enriching metadata for %d chunks", total_chunks)

    for index, chunk in enumerate(chunks):

        # Generate unique chunk ID
        chunk_id = generate_chunk_id(document_id, index)

        # Preserve existing metadata
        metadata = chunk.metadata.copy()

        # Add additional metadata
        metadata.update({
            "document_id": document_id,
            "chunk_id": chunk_id,
            "chunk_index": index,
            "total_chunks": total_chunks,
            "file_name": path.name,
            "file_type": path.suffix.lower().lstrip("."),
            "source_type": "knowledge_base",
            "department": department.strip(),
            "ingested_at": ingested_at
        })

        # Create enriched document
        enriched_chunk = Document(
            id=chunk_id,
            page_content=chunk.page_content,
            metadata=metadata
        )

        enriched_chunks.append(enriched_chunk)

    logger.info("Metadata enrichment completed successfully")

    return enriched_chunks