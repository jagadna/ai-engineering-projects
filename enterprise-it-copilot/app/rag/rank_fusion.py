import logging

from collections import defaultdict
from langchain_core.documents import Document
from langsmith import traceable

logger = logging.getLogger(__name__)

@traceable(
    name="Reciprocal Rank Fusion",
    run_type="chain"
)
def reciprocal_rank_fusion(
    dense_documents: list[Document],
    sparse_documents: list[Document],
    k: int = 60,
    top_k: int = 10
) -> list[Document]:

    if k <= 0 or top_k <= 0:
        raise ValueError("k and top_k must be positive")

    # Store accumulated RRF scores
    scores = defaultdict(float)

    # Store unique documents
    documents = {}

    # Process both retrieval results
    for results in [dense_documents, sparse_documents]:

        seen = set()

        for rank, document in enumerate(results, start=1):

            chunk_id = document.id

            if not chunk_id:
                raise ValueError("Document ID is missing")

            # Prevent duplicate voting within one ranking
            if chunk_id in seen:
                continue

            seen.add(chunk_id)

            # Calculate RRF score
            scores[chunk_id] += 1 / (k + rank)

            # Store unique document
            if chunk_id not in documents:

                documents[chunk_id] = Document(
                    id=chunk_id,
                    page_content=document.page_content,
                    metadata=document.metadata.copy()
                )

            else:
                # Preserve scores from both retrievers
                documents[chunk_id].metadata.update(
                    document.metadata
                )

    # Sort by RRF score in descending order
    ranked_ids = sorted(
        scores,
        key=lambda chunk_id: (-scores[chunk_id], chunk_id)
    )

    # Prepare final ranked documents
    fused_documents = []

    for chunk_id in ranked_ids[:top_k]:

        document = documents[chunk_id]

        document.metadata["rrf_score"] = scores[chunk_id]

        fused_documents.append(document)

    logger.info(
        "RRF returned %d unique documents",
        len(fused_documents)
    )

    return fused_documents