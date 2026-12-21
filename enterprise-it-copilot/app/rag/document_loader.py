import logging

import docx2txt
from pypdf import PdfReader
from langchain_core.documents import Document

from app.rag.document_validator import validate_document


logger = logging.getLogger(__name__)


def load_document(file_path: str) -> list[Document]:

    path = validate_document(file_path)

    extension = path.suffix.lower()

    logger.info("Loading document with extension %s", extension)

    documents = []

    # Load PDF documents
    if extension == ".pdf":

        reader = PdfReader(str(path))

        for page_number, page in enumerate(reader.pages):

            text = page.extract_text() or ""

            document = Document(
                page_content=text,
                metadata={
                    "source": str(path),
                    "page": page_number,
                    "total_pages": len(reader.pages)
                }
            )

            documents.append(document)

    # Load Word documents
    elif extension == ".docx":

        text = docx2txt.process(str(path))

        documents.append(
            Document(
                page_content=text,
                metadata={"source": str(path)}
            )
        )

    # Load text and Markdown documents
    elif extension in {".txt", ".md"}:

        text = path.read_text(encoding="utf-8")

        documents.append(
            Document(
                page_content=text,
                metadata={"source": str(path)}
            )
        )

    else:
        raise ValueError(f"Unsupported extension: {extension}")

    # Validate extracted content
    if not any(doc.page_content.strip() for doc in documents):
        raise ValueError("No readable text found in document")

    logger.info("Loaded %d documents", len(documents))

    return documents