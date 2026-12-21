from langchain_core.documents import Document

from app.rag.document_loader import load_document
from unittest.mock import patch
import pytest
from unittest.mock import patch, MagicMock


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

@patch("app.rag.document_loader.PdfReader")
def test_load_pdf_document(mock_pdf_reader, tmp_path):

    file_path = tmp_path / "policy.pdf"
    file_path.write_bytes(b"dummy pdf content")

    # Create a mock PDF page
    mock_page = MagicMock()

    # Simulate extracted text
    mock_page.extract_text.return_value = "Company password policy"

    # Simulate PDF containing one page
    mock_pdf_reader.return_value.pages = [mock_page]

    documents = load_document(str(file_path))

    assert len(documents) == 1
    assert documents[0].page_content == "Company password policy"
    assert documents[0].metadata["page"] == 0
    assert documents[0].metadata["total_pages"] == 1
    assert documents[0].metadata["source"] == str(file_path)

    mock_pdf_reader.assert_called_once_with(str(file_path))
    mock_page.extract_text.assert_called_once_with()



def test_load_markdown_document(tmp_path):

    file_path = tmp_path / "policy.md"

    content = "# Password Policy\nReset password every 90 days."

    file_path.write_text(content, encoding="utf-8")

    documents = load_document(str(file_path))

    assert len(documents) == 1
    assert documents[0].page_content == content
    assert documents[0].metadata["source"] == str(file_path)


@patch("app.rag.document_loader.docx2txt.process")
def test_load_docx_document(mock_process, tmp_path):

    file_path = tmp_path / "policy.docx"
    file_path.write_bytes(b"dummy docx content")

    mock_process.return_value = "Company IT policy"

    documents = load_document(str(file_path))

    assert len(documents) == 1
    assert documents[0].page_content == "Company IT policy"
    assert documents[0].metadata["source"] == str(file_path)

    mock_process.assert_called_once_with(str(file_path))


def test_whitespace_only_document(tmp_path):

    file_path = tmp_path / "empty.txt"

    file_path.write_text("   \n\n\t   ", encoding="utf-8")

    with pytest.raises(ValueError, match="No readable text found"):
        load_document(str(file_path))


@patch("app.rag.document_loader.PdfReader")
def test_loader_returns_empty_list(mock_pdf_reader, tmp_path):

    file_path = tmp_path / "empty.pdf"
    file_path.write_bytes(b"dummy pdf content")

    # Simulate PDF with no pages
    mock_pdf_reader.return_value.pages = []

    with pytest.raises(ValueError, match="No readable text found"):
        load_document(str(file_path))