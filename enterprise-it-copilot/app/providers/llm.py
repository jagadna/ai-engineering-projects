import logging
from functools import lru_cache

from langchain_groq import ChatGroq
from app.core.config import get_settings


logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_llm() -> ChatGroq:

    settings = get_settings()

    logger.info("Initializing LLM: %s", settings.llm_model)

    llm = ChatGroq(
        model=settings.llm_model,
        api_key=settings.groq_api_key.get_secret_value(),
        temperature=0,
        max_retries=2,
        timeout=30
    )

    return llm


if __name__ == "__main__":

    from app.core.logger import setup_logging

    setup_logging()

    llm1 = get_llm()
    llm2 = get_llm()

    print(llm1 is llm2)

    response = llm1.invoke("What is RAG?")

    print(response.content)