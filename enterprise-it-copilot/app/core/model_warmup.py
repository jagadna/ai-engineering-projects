import logging
from time import perf_counter

from app.providers.embeddings import get_embeddings
from app.providers.reranker import get_reranker


logger = logging.getLogger(__name__)


def warmup_models() -> None:

    logger.info("Starting model warm-up")

    start_time = perf_counter()

    # Preload embedding model
    embeddings = get_embeddings()

    # Warm up embedding model
    embeddings.embed_query("Sample IT support question")

    logger.info("Embedding model warmed up")

    # Preload reranking model
    reranker = get_reranker()

    # Warm up reranking model
    reranker.predict([
        ("Password reset", "Password reset instructions")
    ])

    logger.info("Reranking model warmed up")

    duration = perf_counter() - start_time

    logger.info(
        "Model warm-up completed in %.2f seconds",
        duration
    )