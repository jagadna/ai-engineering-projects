import logging

from langchain_core.documents import Document

from app.providers.vector_store import get_vector_store
from langsmith import traceable

logger = logging.getLogger(__name__)


@traceable(
    name="Dense Retrieval",
    run_type="retriever"
)
def dense_retrieve(
    query: str,
    department: str,
    top_k: int = 10
) -> list[Document]:

    if not query.strip():
        raise ValueError("Query cannot be empty")

    if not department.strip():
        raise ValueError("Department cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be positive")

    # Initialize vector store
    vector_store = get_vector_store()

    logger.info("Performing dense retrieval")

    # Perform similarity search
    results = vector_store.similarity_search_with_score(
        query=query,
        k=top_k,
        filter={
            "department": {"$eq": department.strip()}
        }
    )

    documents = []

    for document, score in results:

        # Preserve existing metadata
        metadata = document.metadata.copy()

        # Attach similarity score
        metadata["dense_score"] = float(score)

        # Create document with consistent chunk ID
        retrieved_document = Document(
            id=metadata["chunk_id"],
            page_content=document.page_content,
            metadata=metadata
        )

        documents.append(retrieved_document)

    logger.info("Retrieved %d dense documents", len(documents))

    return documents