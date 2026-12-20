import logging
from pathlib import Path


logger = logging.getLogger(__name__)


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}

MAX_FILE_SIZE_MB = 10


def validate_document(file_path: str) -> Path:

    path = Path(file_path)

    # Check whether the file exists
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path.name}")

    # Check whether the path represents a file
    if not path.is_file():
        raise ValueError("Provided path is not a file")

    # Validate file extension
    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file extension: {path.suffix}"
        )

    # Get file size in bytes
    file_size = path.stat().st_size

    # Reject empty files
    if file_size == 0:
        raise ValueError("File is empty")

    # Validate maximum file size
    if file_size > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise ValueError(
            f"File exceeds {MAX_FILE_SIZE_MB} MB limit"
        )

    logger.info("Document validated successfully")

    return path