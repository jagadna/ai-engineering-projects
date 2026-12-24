import logging

from langgraph.graph.state import CompiledStateGraph

from app.api.schemas import ChatRequest, ChatResponse
from app.graph.state import GraphState


logger = logging.getLogger(__name__)


def process_chat(
    request: ChatRequest,
    graph: CompiledStateGraph
) -> ChatResponse:

    logger.info("Processing chat request")

    # Prepare initial graph state
    initial_state: GraphState = {
        "question": request.question,
        "search_query": request.question,
        "department": request.department,
        "retry_count": 0,
        "web_search_allowed": request.web_search_allowed
    }

    # Execute LangGraph workflow
    result = graph.invoke(initial_state)

    logger.info(
        "Chat completed. Route: %s, Retries: %d",
        result["route"],
        result["retry_count"]
    )

    # Prepare API response
    return ChatResponse(
        question=request.question,
        answer=result["answer"],
        route=result["route"],
        citations=result.get("citations", []),
        retry_count=result["retry_count"]
    )