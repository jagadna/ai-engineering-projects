import logging

from langchain_core.documents import Document

from app.providers.reranker import get_reranker
from app.core.config import get_settings
from langsmith import traceable
logger = logging.getLogger(__name__)

@traceable(
    name="Cross Encoder Reranking",
    run_type="chain"
)
def rerank_documents(
    query: str,
    documents: list[Document],
    top_k: int = 4
) -> list[Document]:

    if not query.strip():
        raise ValueError("Query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be positive")

    if not documents:
        return []

    # Initialize Cross-Encoder
    reranker = get_reranker()

    # Prepare question-document pairs
    pairs = [
        (query, doc.page_content)
        for doc in documents
    ]

    # Generate relevance scores
    scores = reranker.predict(pairs)

    # Sort documents by relevance score
    ranked_documents = sorted(
        zip(documents, scores, strict=True),
        key=lambda item: item[1],
        reverse=True
    )

    settings = get_settings()

    final_documents = []

    for document, score in ranked_documents:

        # # Skip low-relevance documents
        # if score < settings.reranker_threshold:
        #     continue

        metadata = document.metadata.copy()

        metadata["reranker_score"] = float(score)

        final_documents.append(
            Document(
                id=document.id,
                page_content=document.page_content,
                metadata=metadata
            )
        )

        # Stop after selecting top K relevant documents
        if len(final_documents) >= top_k:
            break

    logger.info(
        "Selected %d documents after relevance filtering",
        len(final_documents)
    )

    return final_documents
