from typing import Literal

from pydantic import BaseModel, Field


class RouteDecision(BaseModel):

    route: Literal[
        "knowledge_base",
        "web_search",
        "direct_answer"
    ] = Field(
        description="Select the appropriate route for the user question"
    )


class ContextGrade(BaseModel):

    is_relevant: bool = Field(
        description=(
            "True if the provided context contains sufficient "
            "information to answer the original user question"
        )
    )


class QueryRewrite(BaseModel):

    rewritten_query: str = Field(
        min_length=1,
        description=(
            "Rewrite the search query to improve retrieval "
            "while preserving the original user intent"
        )
    )