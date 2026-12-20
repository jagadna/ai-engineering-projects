from langchain_core.documents import Document

from app.rag.document_loader import load_document
from unittest.mock import patch
import pytest


def test_load_text_document(tmp_path):

    # Create a temporary text file
    file_path = tmp_path / "policy.txt"

    content = "Employees must reset their password every 90 days."

    file_path.write_text(content, encoding="utf-8")

    # Load the document
    documents = load_document(str(file_path))

    # Verify the output
    assert len(documents) == 1
    assert isinstance(documents[0], Document)
    assert documents[0].page_content == content
    assert documents[0].metadata["source"] == str(file_path)

@patch("app.rag.document_loader.PyPDFLoader")
def test_load_pdf_document(mock_pdf_loader, tmp_path):

    # Create a temporary dummy file
    file_path = tmp_path / "policy.pdf"
    file_path.write_bytes(b"dummy pdf content")

    # Prepare fake documents
    fake_documents = [
        Document(
            page_content="Company password policy",
            metadata={"page": 0}
        )
    ]

    # Configure the mock
    mock_pdf_loader.return_value.load.return_value = fake_documents

    # Call our actual function
    documents = load_document(str(file_path))

    # Verify the results
    assert len(documents) == 1
    assert documents[0].page_content == "Company password policy"

    # Verify that the loader was called correctly
    mock_pdf_loader.assert_called_once_with(str(file_path))
    mock_pdf_loader.return_value.load.assert_called_once_with()



def test_load_markdown_document(tmp_path):

    file_path = tmp_path / "policy.md"

    content = "# Password Policy\nReset password every 90 days."

    file_path.write_text(content, encoding="utf-8")

    documents = load_document(str(file_path))

    assert len(documents) == 1
    assert documents[0].page_content == content
    assert documents[0].metadata["source"] == str(file_path)

@patch("app.rag.document_loader.Docx2txtLoader")
def test_load_docx_document(mock_docx_loader, tmp_path):

    file_path = tmp_path / "policy.docx"
    file_path.write_bytes(b"dummy docx content")

    fake_documents = [
        Document(
            page_content="Company IT policy",
            metadata={"source": str(file_path)}
        )
    ]

    mock_docx_loader.return_value.load.return_value = fake_documents

    documents = load_document(str(file_path))

    assert len(documents) == 1
    assert documents[0].page_content == "Company IT policy"

    mock_docx_loader.assert_called_once_with(str(file_path))
    mock_docx_loader.return_value.load.assert_called_once_with()

def test_whitespace_only_document(tmp_path):

    file_path = tmp_path / "empty.txt"

    file_path.write_text("   \n\n\t   ", encoding="utf-8")

    with pytest.raises(ValueError, match="No readable text found"):
        load_document(str(file_path))

@patch("app.rag.document_loader.PyPDFLoader")
def test_loader_returns_empty_list(mock_pdf_loader, tmp_path):

    file_path = tmp_path / "empty.pdf"
    file_path.write_bytes(b"dummy pdf content")

    mock_pdf_loader.return_value.load.return_value = []

    with pytest.raises(ValueError, match="No readable text found"):
        load_document(str(file_path))