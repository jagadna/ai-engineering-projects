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


if __name__ == "__main__":

    setup_logging()

    logger = logging.getLogger(__name__)

    logger.debug("Debugging information")
    logger.info("Application started")
    logger.warning("No documents retrieved")
    logger.error("Database connection failed")