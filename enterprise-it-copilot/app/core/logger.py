import logging

from app.core.config import get_settings


def setup_logging() -> None:

    settings = get_settings()

    logging.basicConfig(
        level=logging.DEBUG
        if settings.app_env == "development"
        else logging.INFO,

        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",

        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Reduce third-party library logs
    third_party_loggers = [
        "httpx",
        "httpcore",
        "httpx2",
        "httpcore2",
        "urllib3",
        "sentence_transformers",
        "huggingface_hub",
        "transformers",
        "pinecone"
    ]

    for logger_name in third_party_loggers:
        logging.getLogger(logger_name).setLevel(logging.WARNING)