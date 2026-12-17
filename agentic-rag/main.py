from graph import graph


if __name__ == "__main__":

    question = input("Enter your question: ")

    initial_state = {
        "question": question,
        "search_query": question,
        "retry_count": 0
    }

    result = graph.invoke(initial_state)

    print("\nAnswer:", result["answer"])
    print("\nSource:", result["source"])
    print("Retry count:", result["retry_count"])