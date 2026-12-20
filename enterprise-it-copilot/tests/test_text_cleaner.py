import pytest

from app.rag.text_cleaner import clean_text

import pytest

from langchain_core.documents import Document
from app.rag.text_cleaner import clean_text, clean_documents


@pytest.mark.parametrize(
    "input_text, expected_output",
    [
        ("Cafe\u0301", "Café"),
        ("Hello\r\nWorld", "Hello\nWorld"),
        ("Hello\x00World", "HelloWorld"),
        ("Hello\n\n\n\nWorld", "Hello\n\nWorld"),
        ("\n\nHello World\n\n", "Hello World"),
        ("    print('Hello')", "    print('Hello')"),
    ]
)
def test_clean_text(input_text, expected_output):

    result = clean_text(input_text)

    assert result == expected_output



def test_clean_documents():

    documents = [
        Document(
            id="doc_1",
            page_content="\n\nPassword\r\nPolicy\n\n",
            metadata={"source": "policy.pdf", "page": 1}
        )
    ]

    result = clean_documents(documents)

    assert len(result) == 1
    assert result[0].page_content == "Password\nPolicy"
    assert result[0].metadata == documents[0].metadata
    assert result[0].id == "doc_1"



def test_skip_empty_documents():

    documents = [
        Document(page_content="Password Policy"),
        Document(page_content="   \n\n  "),
        Document(page_content="VPN Configuration")
    ]

    result = clean_documents(documents)

    assert len(result) == 2
    assert result[0].page_content == "Password Policy"
    assert result[1].page_content == "VPN Configuration"


def test_all_documents_empty():

    documents = [
        Document(page_content="   "),
        Document(page_content="\n\n"),
        Document(page_content="\x00")
    ]

    with pytest.raises(ValueError, match="No readable documents"):
        clean_documents(documents)

def test_original_document_unchanged():

    original = Document(
        page_content="\n\nHello World\n\n",
        metadata={"source": "sample.txt"}
    )

    result = clean_documents([original])

    assert original.page_content == "\n\nHello World\n\n"
    assert result[0].page_content == "Hello World"

    assert result[0] is not original
    assert result[0].metadata is not original.metadata