import logging
from functools import lru_cache

from langchain_tavily import TavilySearch

from app.core.config import get_settings
from langchain_core.documents import Document

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_web_search() -> TavilySearch:

    settings = get_settings()

    logger.info("Initializing Tavily web search provider")

    web_search = TavilySearch(
        tavily_api_key=settings.tavily_api_key.get_secret_value(),
        max_results=3,
        search_depth="basic"
    )

    return web_search


def search_web(query: str) -> list[Document]:

    web_search = get_web_search()

    logger.info("Performing web search")

    response = web_search.invoke({
        "query": query
    })

    if not isinstance(response, dict) or "results" not in response:
        raise ValueError("Invalid Tavily search response")

    documents = []

    for result in response["results"]:

        document = Document(
            page_content=result["content"],
            metadata={
                "source": result["url"],
                "title": result.get("title"),
                "score": result.get("score"),
                "source_type": "web"
            }
        )

        documents.append(document)

    logger.info("Retrieved %d web documents", len(documents))

    return documents

if __name__ == "__main__":

    from app.core.logger import setup_logging

    setup_logging()

    documents = search_web(
        "How to clear DNS cache in Windows?"
    )

    print("Total documents:", len(documents))

    for i, document in enumerate(documents, start=1):

        print(f"\nDocument {i}")
        print("Type:", type(document))
        print("Content:", document.page_content[:300])
        print("Metadata:", document.metadata)
        print("-" * 60)