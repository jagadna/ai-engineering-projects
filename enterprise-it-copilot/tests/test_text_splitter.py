import pytest

from unittest.mock import patch
from langchain_core.documents import Document

from app.rag.text_splitter import split_documents


@patch("app.rag.text_splitter.get_tokenizer")
@patch("app.rag.text_splitter.get_text_splitter")
def test_split_documents(mock_splitter, mock_tokenizer):

    # Input document
    documents = [
        Document(
            page_content="Password Policy. VPN Policy.",
            metadata={"source": "policy.pdf"}
        )
    ]

    # Simulate generated chunks
    fake_chunks = [
        Document(
            page_content="Password Policy.",
            metadata={"source": "policy.pdf"}
        ),
        Document(
            page_content="VPN Policy.",
            metadata={"source": "policy.pdf"}
        )
    ]

    # Configure mocked splitter
    mock_splitter.return_value.split_documents.return_value = fake_chunks

    # Configure mocked tokenizer
    mock_tokenizer.return_value.encode.return_value = [101, 102, 103]

    # Execute actual function
    result = split_documents(documents)

    # Verify results
    assert len(result) == 2
    assert result[0].page_content == "Password Policy."
    assert result[1].page_content == "VPN Policy."

    assert result[0].metadata["source"] == "policy.pdf"
    assert result[0].metadata["token_count"] == 3
    assert result[1].metadata["token_count"] == 3

    mock_splitter.return_value.split_documents.assert_called_once_with(
        documents
    )


@patch("app.rag.text_splitter.get_text_splitter")
def test_no_chunks_generated(mock_splitter):

    documents = [
        Document(page_content="Sample document")
    ]

    # Simulate empty chunks
    mock_splitter.return_value.split_documents.return_value = []

    with pytest.raises(ValueError, match="No chunks generated"):
        split_documents(documents)


@patch("app.rag.text_splitter.get_tokenizer")
@patch("app.rag.text_splitter.get_text_splitter")
def test_token_limit_exceeded(mock_splitter, mock_tokenizer):

    documents = [
        Document(page_content="Sample document")
    ]

    fake_chunks = [
        Document(page_content="Large chunk")
    ]

    mock_splitter.return_value.split_documents.return_value = fake_chunks

    # Simulate 257 tokens
    mock_tokenizer.return_value.encode.return_value = [1] * 257

    with pytest.raises(ValueError, match="Chunk exceeds embedding model limit"):
        split_documents(documents)

@patch("app.rag.text_splitter.get_tokenizer")
@patch("app.rag.text_splitter.get_text_splitter")
def test_exact_token_limit(mock_splitter, mock_tokenizer):

    documents = [
        Document(page_content="Sample document")
    ]

    fake_chunks = [
        Document(page_content="Valid chunk")
    ]

    mock_splitter.return_value.split_documents.return_value = fake_chunks

    # Simulate exactly 256 tokens
    mock_tokenizer.return_value.encode.return_value = [1] * 256

    result = split_documents(documents)

    assert len(result) == 1
    assert result[0].metadata["token_count"] == 256

def test_empty_documents():

    with pytest.raises(ValueError, match="No documents provided"):
        split_documents([])