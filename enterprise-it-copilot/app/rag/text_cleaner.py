import re
import unicodedata
import logging

from langchain_core.documents import Document


logger = logging.getLogger(__name__)

def clean_text(text: str) -> str:

    # Normalize Unicode characters
    text = unicodedata.normalize("NFC", text)

    # Standardize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove unwanted control characters
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", text)

    # Reduce excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove surrounding blank lines
    text = text.strip("\n")

    return text



def clean_documents(documents: list[Document]) -> list[Document]:

    logger.info("Cleaning %d documents", len(documents))

    cleaned_documents = []

    for document in documents:

        # Clean the extracted text
        cleaned_text = clean_text(document.page_content)

        # Skip documents with no readable content
        if not cleaned_text.strip():
            continue

        # Create a new document preserving metadata
        cleaned_document = Document(
            id=document.id,
            page_content=cleaned_text,
            metadata=document.metadata.copy()
        )

        cleaned_documents.append(cleaned_document)

    # Ensure at least one readable document remains
    if not cleaned_documents:
        raise ValueError("No readable documents after cleaning")

    logger.info(
        "Successfully cleaned %d documents",
        len(cleaned_documents)
    )

    return cleaned_documents