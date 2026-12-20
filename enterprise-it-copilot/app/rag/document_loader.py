import logging

from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader,
)
from langchain_core.documents import Document

from app.rag.document_validator import validate_document


logger = logging.getLogger(__name__)


def load_document(file_path: str) -> list[Document]:

    # Validate the document
    path = validate_document(file_path)

    # Extract file extension
    extension = path.suffix.lower()

    logger.info("Loading document with extension %s", extension)

    # Select the appropriate loader
    if extension == ".pdf":
        loader = PyPDFLoader(str(path))

    elif extension == ".docx":
        loader = Docx2txtLoader(str(path))

    elif extension in {".txt", ".md"}:
        loader = TextLoader(str(path), encoding="utf-8")

    else:
        raise ValueError(f"Unsupported extension: {extension}")

    # Extract document content
    documents = loader.load()

    # Check whether readable content exists
    if not any(doc.page_content.strip() for doc in documents):
        raise ValueError("No readable text found in document")

    logger.info("Loaded %d documents", len(documents))

    return documents