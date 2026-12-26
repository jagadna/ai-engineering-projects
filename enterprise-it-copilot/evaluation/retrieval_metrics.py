def recall_at_k(
    retrieved_documents: list[str],
    relevant_documents: list[str],
    k: int
) -> float:

    if k <= 0:
        raise ValueError("k must be greater than zero")

    if not relevant_documents:
        raise ValueError("Relevant documents cannot be empty")

    top_k_documents = retrieved_documents[:k]

    relevant_set = set(relevant_documents)

    retrieved_set = set(top_k_documents)

    matched_documents = relevant_set.intersection(retrieved_set)

    return len(matched_documents) / len(relevant_set)


def precision_at_k(
    retrieved_documents: list[str],
    relevant_documents: list[str],
    k: int
) -> float:

    if k <= 0:
        raise ValueError("k must be greater than zero")

    if not relevant_documents:
        raise ValueError("Relevant documents cannot be empty")

    top_k_documents = retrieved_documents[:k]

    relevant_set = set(relevant_documents)

    retrieved_set = set(top_k_documents)

    matched_documents = relevant_set.intersection(retrieved_set)

    return len(matched_documents) / k

def reciprocal_rank(
    retrieved_documents: list[str],
    relevant_documents: list[str]
) -> float:

    if not relevant_documents:
        raise ValueError("Relevant documents cannot be empty")

    relevant_set = set(relevant_documents)

    for rank, document in enumerate(
        retrieved_documents, start=1
    ):

        if document in relevant_set:
            return 1 / rank

    return 0.0

def mean_reciprocal_rank(
    reciprocal_ranks: list[float]
) -> float:

    if not reciprocal_ranks:
        raise ValueError("Reciprocal ranks cannot be empty")

    return sum(reciprocal_ranks) / len(reciprocal_ranks)


if __name__ == "__main__":

    retrieved = [
        "password_policy.txt",
        "laptop_policy.txt",
        "software_policy.txt",
        "it_policy.txt"
    ]

    relevant = [
        "password_policy.txt",
        "it_policy.txt"
    ]

    for k in [1, 2, 3, 4]:

        recall = recall_at_k(retrieved, relevant, k)

        precision = precision_at_k(retrieved, relevant, k)

        print("-" * 40)
        print(f"Recall@{k}: {recall:.2%}")
        print(f"Precision@{k}: {precision:.2%}")

        print("-" * 40)

        rr = reciprocal_rank(retrieved, relevant)

        print(f"Reciprocal Rank: {rr:.4f}")

