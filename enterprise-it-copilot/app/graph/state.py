from typing import TypedDict, Literal, NotRequired

from langchain_core.documents import Document


class GraphState(TypedDict):

    # User input
    question: str
    department: str

    # Routing
    route: NotRequired[
        Literal["knowledge_base", "web_search", "direct_answer"]
    ]

    # Retrieval
    search_query: str
    documents: NotRequired[list[Document]]

    # Context
    context: NotRequired[str]

    # Context grading
    is_relevant: NotRequired[bool]

    # Retry management
    retry_count: int

    # Web search
    web_search_allowed: bool
    web_documents: NotRequired[list[Document]]

    # Response
    answer: NotRequired[str]
    citations: NotRequired[list[dict]]