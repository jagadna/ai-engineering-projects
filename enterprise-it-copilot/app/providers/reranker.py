import logging

from functools import lru_cache

from sentence_transformers import CrossEncoder

from app.core.config import get_settings


logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_reranker() -> CrossEncoder:

    settings = get_settings()

    logger.info(
        "Initializing cross-encoder model: %s",
        settings.reranker_model
    )

    reranker = CrossEncoder(
        settings.reranker_model,
        device="cpu"
    )

    return reranker

if __name__ == "__main__":

    from app.core.logger import setup_logging

    setup_logging()

    reranker = get_reranker()

    question = "How frequently should employees reset their passwords?"

    documents = [
        "Employees are eligible for laptop replacement every four years.",

        "VPN access requires manager approval.",

        "Employees must reset their passwords every 90 days.",

        "Employees must install antivirus software.",

        "Passwords must contain at least 12 characters."
    ]

    # Prepare question-document pairs
    pairs = [
        (question, document)
        for document in documents
    ]

    # Calculate relevance scores
    scores = reranker.predict(pairs)

    for document, score in zip(documents, scores):

        print("-" * 60)
        print("Document:", document)
        print("Relevance Score:", float(score))