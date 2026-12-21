import logging
from functools import lru_cache

from transformers import AutoTokenizer, PreTrainedTokenizerBase
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import get_settings
from langchain_core.documents import Document

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_tokenizer() -> PreTrainedTokenizerBase:

    settings = get_settings()

    logger.info("Initializing embedding model tokenizer")

    tokenizer = AutoTokenizer.from_pretrained(
        settings.embedding_model
    )

    return tokenizer


@lru_cache(maxsize=1)
def get_text_splitter() -> RecursiveCharacterTextSplitter:

    settings = get_settings()

    tokenizer = get_tokenizer()

    logger.info("Initializing token-aware text splitter")

    text_splitter = RecursiveCharacterTextSplitter.from_huggingface_tokenizer(
        tokenizer=tokenizer,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", " ", ""]
    )

    return text_splitter



def split_documents(documents: list[Document]) -> list[Document]:

    if not documents:
        raise ValueError("No documents provided for splitting")

    logger.info("Splitting %d documents", len(documents))

    # Initialize text splitter
    text_splitter = get_text_splitter()

    # Split documents into smaller chunks
    chunks = text_splitter.split_documents(documents)

    if not chunks:
        raise ValueError("No chunks generated from documents")

    # Initialize tokenizer
    tokenizer = get_tokenizer()

    # Validate final chunk lengths
    for chunk in chunks:

        token_count = len(
            tokenizer.encode(
                chunk.page_content,
                add_special_tokens=True,
                truncation=False
            )
        )

        # MiniLM embedding model's sequence limit
        if token_count > 256:
            raise ValueError(
                f"Chunk exceeds embedding model limit: {token_count} tokens"
            )

        # Enrich metadata with token count
        chunk.metadata["token_count"] = token_count

    logger.info(
        "Generated %d chunks from %d documents",
        len(chunks),
        len(documents)
    )

    return chunks