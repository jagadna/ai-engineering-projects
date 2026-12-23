import logging

from app.core.config import get_settings
from app.graph.state import GraphState


logger = logging.getLogger(__name__)


def route_after_router(state: GraphState) -> str:

    route = state["route"]

    logger.info("Routing to: %s", route)

    return route


def route_after_grading(state: GraphState) -> str:

    settings = get_settings()

    # Sufficient evidence available
    if state["is_relevant"]:
        return "generate_answer"

    # Retry internal retrieval
    if state["retry_count"] < settings.max_retries:
        return "rewrite_query"

    # Attempt permitted web search
    if state["web_search_allowed"]:
        return "web_search"

    # No remaining options
    return "fallback"


def route_after_web_grading(state: GraphState) -> str:

    if state["is_relevant"]:
        return "generate_answer"

    return "fallback"