from app.graph.workflow import build_graph
from app.graph.state import GraphState

from evaluation.dataset_loader import load_evaluation_dataset
from evaluation.answer_evaluator import evaluate_answer



def evaluate_all_answers():

    graph = build_graph()

    samples = load_evaluation_dataset()

    correctness_scores = []
    faithfulness_scores = []
    relevance_scores = []

    for sample in samples:

        initial_state: GraphState = {
            "question": sample.question,
            "search_query": sample.question,
            "department": sample.department,
            "retry_count": 0,
            "web_search_allowed": False
        }

        # Execute RAG pipeline
        result = graph.invoke(initial_state)

        generated_answer = result["answer"]
        context = result.get("context", "")

        # Evaluate generated answer
        evaluation = evaluate_answer(
            question=sample.question,
            context=context,
            expected_answer=sample.expected_answer,
            generated_answer=generated_answer
        )

        # Store evaluation scores
        correctness_scores.append(evaluation.is_correct)

        faithfulness_scores.append(evaluation.is_faithful)

        relevance_scores.append(evaluation.is_relevant)

        # Display individual results
        print("=" * 60)
        print("Question ID:", sample.id)
        print("Question:", sample.question)
        print("Expected Answer:", sample.expected_answer)
        print("Generated Answer:", generated_answer)
        print("Correctness:", evaluation.is_correct)
        print("Faithfulness:", evaluation.is_faithful)
        print("Relevance:", evaluation.is_relevant)
        print("Reason:", evaluation.reason)

    # Calculate average scores
    total = len(samples)

    correctness = sum(correctness_scores) / total
    faithfulness = sum(faithfulness_scores) / total
    relevance = sum(relevance_scores) / total

    print("\n========== GENERATION EVALUATION ==========")
    print("Total Questions:", total)
    print(f"Answer Correctness: {correctness:.2%}")
    print(f"Faithfulness: {faithfulness:.2%}")
    print(f"Answer Relevance: {relevance:.2%}")


if __name__ == "__main__":
    evaluate_all_answers()