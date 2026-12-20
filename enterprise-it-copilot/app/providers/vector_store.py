import logging

from functools import lru_cache
from pinecone import Pinecone, ServerlessSpec

from app.core.config import get_settings
import time

from langchain_pinecone import PineconeVectorStore
from langchain_core.vectorstores import VectorStoreRetriever
from app.providers.embeddings import get_embeddings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_pinecone_client() -> Pinecone:

    settings = get_settings()

    logger.info("Initializing Pinecone client")

    return Pinecone(
        api_key=settings.pinecone_api_key.get_secret_value()
    )


def ensure_index() -> None:

    settings = get_settings()
    pc = get_pinecone_client()

    index_name = settings.pinecone_index_name
    dimension = get_embedding_dimension()

    if not pc.has_index(index_name):

        logger.info("Creating index: %s", index_name)

        pc.create_index(
            name=index_name,
            dimension=dimension,
            metric="cosine",
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1"
            ),
            timeout=60
        )

    # Retrieve index details
    index_info = pc.describe_index(index_name)

    # Validate embedding dimensions
    if index_info.dimension != dimension:
        raise ValueError(
            f"Dimension mismatch: "
            f"Index={index_info.dimension}, "
            f"Embedding={dimension}"
        )

    # Wait for index readiness
    deadline = time.monotonic() + 60

    while not index_info.status.ready:

        if time.monotonic() >= deadline:
            raise TimeoutError("Pinecone index is not ready")

        logger.info("Waiting for Pinecone index...")

        time.sleep(2)

        index_info = pc.describe_index(index_name)

    logger.info("Pinecone index is ready")






@lru_cache(maxsize=1)
def get_embedding_dimension() -> int:

    embeddings = get_embeddings()

    vector = embeddings.embed_query("dimension check")

    dimension = len(vector)

    logger.info("Embedding dimension: %s", dimension)

    return dimension


@lru_cache(maxsize=1)
def get_vector_store() -> PineconeVectorStore:

    settings = get_settings()

    # Ensure index exists and is ready
    ensure_index()

    # Get cached Pinecone client
    pc = get_pinecone_client()

    # Connect to the index
    index = pc.Index(settings.pinecone_index_name)

    # Get cached embedding model
    embeddings = get_embeddings()

    logger.info("Initializing Pinecone vector store")

    # Initialize vector store
    vector_store = PineconeVectorStore(
        index=index,
        embedding=embeddings
    )

    return vector_store




@lru_cache(maxsize=1)
def get_retriever() -> VectorStoreRetriever:

    settings = get_settings()

    vector_store = get_vector_store()

    logger.info("Initializing retriever")

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": settings.top_k}
    )

    return retriever

if __name__ == "__main__":

    from app.core.logger import setup_logging

    setup_logging()

    retriever = get_retriever()

    documents = retriever.invoke(
        "How do I reset my password?"
    )

    print("Retrieved documents:", len(documents))