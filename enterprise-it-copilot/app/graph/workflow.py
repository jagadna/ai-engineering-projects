import logging

from functools import lru_cache

from langgraph.graph import StateGraph, START, END

from app.graph.state import GraphState

from app.graph.nodes import (
    router_node,
    retrieve_node,
    prepare_context_node,
    grade_context_node,
    rewrite_query_node,
    web_search_node,
    generate_answer_node,
    direct_answer_node,
    fallback_node
)

from app.graph.edges import (
    route_after_router,
    route_after_grading,
    route_after_web_grading
)


logger = logging.getLogger(__name__)











@lru_cache(maxsize=1)
def build_graph():

    logger.info("Building LangGraph workflow")

    # Step 1: Initialize graph
    workflow = StateGraph(GraphState)

    # Step 2: Register nodes
    workflow.add_node("router", router_node)

    workflow.add_node("retrieve", retrieve_node)

    workflow.add_node(
        "prepare_context", prepare_context_node
    )

    workflow.add_node(
        "grade_context", grade_context_node
    )

    workflow.add_node("rewrite_query", rewrite_query_node)

    workflow.add_node("web_search", web_search_node)

    workflow.add_node(
        "prepare_web_context", prepare_context_node
    )

    workflow.add_node(
        "grade_web_context", grade_context_node
    )

    workflow.add_node("generate_answer", generate_answer_node)

    workflow.add_node("direct_answer", direct_answer_node)

    workflow.add_node("fallback", fallback_node)

    # Step 3: Define entry point
    workflow.add_edge(START, "router")

    # Step 4: Conditional routing after router
    workflow.add_conditional_edges(
        "router",
        route_after_router,
        {
            "knowledge_base": "retrieve",
            "web_search": "web_search",
            "direct_answer": "direct_answer"
        }
    )

    # Step 5: Internal retrieval flow
    workflow.add_edge("retrieve", "prepare_context")

    workflow.add_edge("prepare_context", "grade_context")

    # Step 6: Conditional routing after grading
    workflow.add_conditional_edges(
        "grade_context",
        route_after_grading,
        {
            "generate_answer": "generate_answer",
            "rewrite_query": "rewrite_query",
            "web_search": "web_search",
            "fallback": "fallback"
        }
    )

    # Step 7: Retry retrieval after rewriting
    workflow.add_edge("rewrite_query", "retrieve")

    # Step 8: Web search flow
    workflow.add_edge("web_search", "prepare_web_context")

    workflow.add_edge(
        "prepare_web_context", "grade_web_context"
    )

    # Step 9: Conditional routing after web grading
    workflow.add_conditional_edges(
        "grade_web_context",
        route_after_web_grading,
        {
            "generate_answer": "generate_answer",
            "fallback": "fallback"
        }
    )

    # Step 10: Define termination points
    workflow.add_edge("generate_answer", END)

    workflow.add_edge("direct_answer", END)

    workflow.add_edge("fallback", END)

    # Step 11: Compile graph
    graph = workflow.compile()

    logger.info("LangGraph workflow compiled successfully")

    return graph




if __name__ == "__main__":

    from app.core.logger import setup_logging

    setup_logging()
    logging.disable(logging.INFO)

    # Initialize compiled graph
    graph = build_graph()

    question = "What is the latest stable version of Python?"

    # Prepare initial state
    initial_state: GraphState = {
        "question": question,
        "search_query": question,
        "department": "IT",
        "retry_count": 0,
        "web_search_allowed": False
    }

    print("\n========== GRAPH EXECUTION ==========")

    # Execute graph and observe node updates
    for event in graph.stream(
        initial_state,
        stream_mode="updates"
    ):

        for node_name, updates in event.items():

            print("\n" + "=" * 60)
            print("Executed Node:", node_name)
            print("=" * 60)

            for key, value in updates.items():

                if key in ("documents", "web_documents"):
                    print(f"{key}: {len(value)} documents")

                elif key == "context":
                    print(f"Context length: {len(value)} characters")

                else:
                    print(f"{key}: {value}")