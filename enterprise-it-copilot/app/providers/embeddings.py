import logging
from functools import lru_cache

from langchain_huggingface import HuggingFaceEmbeddings

from app.core.config import get_settings


logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_embeddings() -> HuggingFaceEmbeddings:

    settings = get_settings()

    logger.info(
        "Initializing embedding model: %s",
        settings.embedding_model
    )

    embeddings = HuggingFaceEmbeddings(
        model_name=settings.embedding_model,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )

    return embeddings


if __name__ == "__main__":

    from app.core.logger import setup_logging

    setup_logging()

    embeddings = get_embeddings()

    vector = embeddings.embed_query(
        "How do I reset my company password?"
    )

    print("Embedding dimensions:", len(vector))
    print("First five values:", vector[:5])

    print("Same object:", embeddings is get_embeddings())