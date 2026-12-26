from app.core.config import get_settings
from app.services.retrieval_service import hybrid_retrieve

from evaluation.dataset_loader import load_evaluation_dataset

from evaluation.retrieval_metrics import (
    recall_at_k,
    precision_at_k,
    reciprocal_rank,
    mean_reciprocal_rank
)


def evaluate_retrieval():

    settings = get_settings()

    k = settings.top_k

    samples = load_evaluation_dataset()

    recall_scores = []
    precision_scores = []
    reciprocal_ranks = []

    for sample in samples:

        # Perform actual hybrid retrieval
        documents = hybrid_retrieve(
            query=sample.question,
            department=sample.department
        )

        # Extract retrieved file names in ranked order
        retrieved_documents = [
            doc.metadata["file_name"]
            for doc in documents
        ]

        # Get expected documents from golden dataset
        relevant_documents = sample.relevant_documents

        # Calculate evaluation metrics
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

        # Store individual scores
        recall_scores.append(recall)
        precision_scores.append(precision)
        reciprocal_ranks.append(rr)

        # Display individual results
        print("=" * 60)
        print("Question ID:", sample.id)
        print("Question:", sample.question)
        print("Expected:", relevant_documents)
        print("Retrieved:", retrieved_documents)
        print(f"Recall@{k}: {recall:.2%}")
        print(f"Precision@{k}: {precision:.2%}")
        print(f"Reciprocal Rank: {rr:.4f}")

    # Calculate overall metrics
    average_recall = sum(recall_scores) / len(samples)

    average_precision = sum(precision_scores) / len(samples)

    mrr = mean_reciprocal_rank(reciprocal_ranks)

    print("\n========== EVALUATION SUMMARY ==========")
    print("Total Questions:", len(samples))
    print(f"Average Recall@{k}: {average_recall:.2%}")
    print(f"Average Precision@{k}: {average_precision:.2%}")
    print(f"MRR@{k}: {mrr:.4f}")


if __name__ == "__main__":
    evaluate_retrieval()