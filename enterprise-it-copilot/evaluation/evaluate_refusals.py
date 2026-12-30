import json
from pathlib import Path

from app.graph.workflow import build_graph
from app.graph.state import GraphState


def evaluate_refusals():

    graph = build_graph()

    dataset_path = (
        Path(__file__).resolve().parent
        / "datasets"
        / "unanswerable_dataset.json"
    )

    with dataset_path.open("r", encoding="utf-8") as file:
        samples = json.load(file)

    if not isinstance(samples, list) or not samples:
        raise ValueError("Dataset must be a non-empty list")

    correct_refusals = 0

    for sample in samples:

        initial_state: GraphState = {
            "question": sample["question"],
            "search_query": sample["question"],
            "department": sample["department"],
            "retry_count": 0,
            "web_search_allowed": False
        }

        executed_nodes = []
        answer = ""

        for event in graph.stream(
            initial_state,
            stream_mode="updates"
        ):

            for node_name, updates in event.items():

                executed_nodes.append(node_name)

                if updates and "answer" in updates:
                    answer = updates["answer"]

        refused = "fallback" in executed_nodes

        if refused:
            correct_refusals += 1

        print("=" * 60)
        print("Question ID:", sample["id"])
        print("Question:", sample["question"])
        print("Executed Nodes:", executed_nodes)
        print("Answer:", answer)
        print("Fallback Executed:", refused)

    total = len(samples)

    refusal_rate = correct_refusals / total

    print("\n========== REFUSAL EVALUATION ==========")
    print("Total Questions:", total)
    print("Fallback Executions:", correct_refusals)
    print("Non-Fallback Responses:", total - correct_refusals)
    print(f"Fallback Rate: {refusal_rate:.2%}")


if __name__ == "__main__":
    evaluate_refusals()