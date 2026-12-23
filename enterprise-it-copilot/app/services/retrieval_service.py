import logging

from langchain_core.documents import Document

from app.core.config import get_settings
from app.rag.dense_retriever import dense_retrieve
from app.rag.sparse_retriever import sparse_retrieve
from app.rag.rank_fusion import reciprocal_rank_fusion
from app.rag.reranking import rerank_documents


logger = logging.getLogger(__name__)


def hybrid_retrieve(
    query: str,
    department: str
) -> list[Document]:

    settings = get_settings()

    logger.info("Starting hybrid retrieval")

    # Step 1: Dense retrieval
    dense_documents = dense_retrieve(
        query=query,
        department=department,
        top_k=10
    )

    # Step 2: Sparse retrieval
    sparse_documents = sparse_retrieve(
        query=query,
        department=department,
        top_k=10
    )

    # Step 3: Combine results using RRF
    fused_documents = reciprocal_rank_fusion(
        dense_documents=dense_documents,
        sparse_documents=sparse_documents,
        k=60,
        top_k=10
    )

    # Step 4: Handle empty retrieval
    if not fused_documents:
        logger.warning("No documents retrieved")
        return []

    # Step 5: Cross-Encoder reranking
    final_documents = rerank_documents(
        query=query,
        documents=fused_documents,
        top_k=settings.top_k
    )

    logger.info(
        "Hybrid retrieval completed with %d documents",
        len(final_documents)
    )

    return final_documents


if __name__ == "__main__":

    from app.core.logger import setup_logging

    setup_logging()

    question = "How frequently should employees reset their passwords?"

    documents = hybrid_retrieve(
        query=question,
        department="IT"
    )

    print("\n========== HYBRID RETRIEVAL RESULTS ==========")

    print("Total documents:", len(documents))

    for rank, doc in enumerate(documents, start=1):

        print("-" * 60)

        print("Final Rank:", rank)
        print("Chunk ID:", doc.id)
        print("File Name:", doc.metadata.get("file_name"))
        print("Dense Score:", doc.metadata.get("dense_score"))
        print("BM25 Score:", doc.metadata.get("bm25_score"))
        print("RRF Score:", doc.metadata.get("rrf_score"))
        print("Reranker Score:", doc.metadata.get("reranker_score"))
        print("Content:", doc.page_content)