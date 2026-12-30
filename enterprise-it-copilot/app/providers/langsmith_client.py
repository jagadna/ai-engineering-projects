import logging
from functools import lru_cache

from langsmith import Client

from app.core.config import get_settings


logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_langsmith_client() -> Client:

    settings = get_settings()

    if not settings.langsmith_api_key:
        raise ValueError("LangSmith API key is missing")

    logger.info("Initializing LangSmith client")

    return Client(
        api_key=settings.langsmith_api_key.get_secret_value(),
        hide_inputs=True,
        hide_outputs=True
    )