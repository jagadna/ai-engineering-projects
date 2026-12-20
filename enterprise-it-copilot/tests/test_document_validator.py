from app.rag.document_validator import validate_document
import pytest

def test_valid_document(tmp_path):

    # Create a temporary file
    file_path = tmp_path / "sample.txt"

    # Write sample content
    file_path.write_text("Enterprise IT Support Policy")

    # Validate the document
    result = validate_document(str(file_path))

    # Verify the result
    assert result == file_path


def test_missing_file(tmp_path):

    # Construct a path without creating the file
    file_path = tmp_path / "missing.pdf"

    # Verify that the expected exception is raised
    with pytest.raises(FileNotFoundError):
        validate_document(str(file_path))


def test_unsupported_extension(tmp_path):

    file_path = tmp_path / "sample.exe"
    file_path.write_text("Sample content")

    with pytest.raises(ValueError, match="Unsupported file extension"):
        validate_document(str(file_path))

def test_empty_file(tmp_path):

    file_path = tmp_path / "empty.txt"
    file_path.touch()

    with pytest.raises(ValueError, match="File is empty"):
        validate_document(str(file_path))

def test_file_exceeds_size_limit(tmp_path):

    file_path = tmp_path / "large.pdf"

    with file_path.open("wb") as file:
        file.truncate(11 * 1024 * 1024)

    with pytest.raises(ValueError, match="File exceeds"):
        validate_document(str(file_path))

def test_directory_instead_of_file(tmp_path):

    directory = tmp_path / "documents"
    directory.mkdir()

    with pytest.raises(ValueError, match="Provided path is not a file"):
        validate_document(str(directory))