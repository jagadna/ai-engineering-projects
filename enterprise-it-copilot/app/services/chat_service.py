import logging

from langgraph.graph.state import CompiledStateGraph

from app.api.schemas import ChatRequest, ChatResponse
from app.graph.state import GraphState
from langsmith import tracing_context

from app.core.config import get_settings
from app.providers.langsmith_client import get_langsmith_client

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
    settings = get_settings()

    tracing_enabled = (
        settings.langsmith_tracing
        and bool(settings.langsmith_api_key)
    )

    client = (
        get_langsmith_client()
        if tracing_enabled
        else None
    )

    with tracing_context(
        enabled=tracing_enabled,
        client=client,
        project_name=settings.langsmith_project
    ):
        result = graph.invoke(
            initial_state,
            config={
                "run_name": "Enterprise IT Copilot"
            }
        )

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