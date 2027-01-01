import json
import logging
import re

from contextlib import closing
from langchain_core.documents import Document

from app.db.database import get_connection
from langsmith import traceable

logger = logging.getLogger(__name__)

@traceable(
    name="Sparse Retrieval - BM25",
    run_type="retriever"
)
def sparse_retrieve(
    query: str,
    department: str,
    top_k: int = 10
) -> list[Document]:

    if not query.strip():
        raise ValueError("Query cannot be empty")

    if not department.strip():
        raise ValueError("Department cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be positive")

    # Step 1: Extract searchable keywords
    tokens = re.findall(r"\w+(?:-\w+)*", query.lower())

    if not tokens:
        return []

    # Step 2: Prepare FTS5 search query
    search_query = " OR ".join(
        f'"{token}"' for token in tokens
    )

    logger.info("Performing BM25 sparse retrieval")

    # Step 3: Execute BM25 search
    with closing(get_connection()) as connection:

        cursor = connection.execute(
            """
            SELECT
                chunk_id,
                content,
                metadata,
                bm25(chunks_fts) AS score
            FROM chunks_fts
            WHERE chunks_fts MATCH ?
            AND department = ? COLLATE NOCASE
            ORDER BY score ASC, chunk_id ASC
            LIMIT ?
            """,
            (search_query, department.strip(), top_k)
        )

        rows = cursor.fetchall()

    # Step 4: Convert results into LangChain documents
    documents = []

    for row in rows:

        metadata = json.loads(row["metadata"])

        metadata["bm25_score"] = row["score"]

        document = Document(
            id=row["chunk_id"],
            page_content=row["content"],
            metadata=metadata
        )

        documents.append(document)

    logger.info("Retrieved %d sparse documents", len(documents))

    return documents


if __name__ == "__main__":

    from app.core.logger import setup_logging

    setup_logging()

    question = "How frequently should employees reset their passwords?"

    documents = sparse_retrieve(
        query=question,
        department="IT",
        top_k=5
    )

    print("Total documents retrieved:", len(documents))

    for index, document in enumerate(documents, start=1):

        print("-" * 60)
        print("Rank:", index)
        print("Chunk ID:", document.id)
        print("BM25 Score:", document.metadata["bm25_score"])
        print("Department:", document.metadata["department"])
        print("File name:", document.metadata["file_name"])
        print("Content:", document.page_content)