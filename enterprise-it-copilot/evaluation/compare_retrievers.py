from app.core.config import get_settings

from app.rag.dense_retriever import dense_retrieve

from app.rag.sparse_retriever import sparse_retrieve

from app.rag.rank_fusion import reciprocal_rank_fusion

from app.rag.reranking import rerank_documents

from evaluation.dataset_loader import load_evaluation_dataset

from evaluation.retrieval_metrics import (
    recall_at_k,
    precision_at_k,
    reciprocal_rank,
    mean_reciprocal_rank
)
from langchain_core.documents import Document

def evaluate_documents(
    documents: list[Document],
    relevant_documents: list[str],
    k: int
) -> dict[str, float]:

    retrieved_documents = [
        doc.metadata["file_name"]
        for doc in documents
    ]

    recall = recall_at_k(
        retrieved_documents,
        relevant_documents,
        k
    )

    precision = precision_at_k(
        retrieved_documents,
        relevant_documents,
        k
    )

    rr = reciprocal_rank(
        retrieved_documents[:k],
        relevant_documents
    )

    return {
        "recall": recall,
        "precision": precision,
        "reciprocal_rank": rr
    }
def compare_retrievers():

    settings = get_settings()
    k = settings.top_k

    samples = load_evaluation_dataset()

    results = {
        "dense": [],
        "sparse": [],
        "hybrid": [],
        "hybrid_reranked": []
    }

    for sample in samples:

        # Dense retrieval
        dense_documents = dense_retrieve(
            query=sample.question,
            department=sample.department,
            top_k=10
        )

        # Sparse retrieval
        sparse_documents = sparse_retrieve(
            query=sample.question,
            department=sample.department,
            top_k=10
        )

        # Reciprocal Rank Fusion
        hybrid_documents = reciprocal_rank_fusion(
            dense_documents=dense_documents,
            sparse_documents=sparse_documents,
            k=60,
            top_k=10
        )

        # Cross-encoder reranking
        reranked_documents = rerank_documents(
            query=sample.question,
            documents=hybrid_documents,
            top_k=k
        )

        # Group retrieval results
        strategies = {
            "dense": dense_documents,
            "sparse": sparse_documents,
            "hybrid": hybrid_documents,
            "hybrid_reranked": reranked_documents
        }

        # Evaluate each retrieval strategy
        for strategy, documents in strategies.items():

            metrics = evaluate_documents(
                documents=documents,
                relevant_documents=sample.relevant_documents,
                k=k
            )

            results[strategy].append(metrics)

    return results


def print_evaluation_summary(results: dict):

    k = get_settings().top_k

    print("\n========== RETRIEVAL COMPARISON ==========")

    for strategy, metrics in results.items():

        recall_scores = [
            item["recall"] for item in metrics
        ]

        precision_scores = [
            item["precision"] for item in metrics
        ]

        reciprocal_ranks = [
            item["reciprocal_rank"] for item in metrics
        ]

        average_recall = sum(recall_scores) / len(metrics)

        average_precision = sum(precision_scores) / len(metrics)

        mrr = mean_reciprocal_rank(reciprocal_ranks)

        print("-" * 50)
        print("Strategy:", strategy.upper())
        print(f"Recall@{k}: {average_recall:.2%}")
        print(f"Precision@{k}: {average_precision:.2%}")
        print(f"MRR@{k}: {mrr:.4f}")

if __name__ == "__main__":

    results = compare_retrievers()

    print_evaluation_summary(results)