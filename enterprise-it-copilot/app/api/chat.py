import logging

from fastapi import APIRouter, Request

from app.api.schemas import ChatRequest, ChatResponse
from app.services.chat_service import process_chat


logger = logging.getLogger(__name__)


# Initialize API router
router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


# Chat endpoint
@router.post("", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    request: Request
) -> ChatResponse:

    logger.info("Received chat request")

    # Access compiled LangGraph workflow
    graph = request.app.state.graph

    # Execute chat service
    response = process_chat(
        request=payload,
        graph=graph
    )

    return response