import logging

from langchain_core.documents import Document

from app.providers.vector_store import get_vector_store


logger = logging.getLogger(__name__)


def index_documents(chunks: list[Document]) -> list[str]:

    if not chunks:
        raise ValueError("No chunks provided for indexing")

    # Extract chunk IDs
    chunk_ids = [
        chunk.metadata["chunk_id"]
        for chunk in chunks
    ]

    # Validate unique chunk IDs
    if len(chunk_ids) != len(set(chunk_ids)):
        raise ValueError("Duplicate chunk IDs detected")

    # Initialize vector store
    vector_store = get_vector_store()

    logger.info("Indexing %d chunks into Pinecone", len(chunks))

    # Generate embeddings and upload to Pinecone
    stored_ids = vector_store.add_documents(
        documents=chunks,
        ids=chunk_ids
    )

    logger.info("Indexed %d chunks", len(stored_ids))

    return stored_ids