import logging
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from app.api.schemas import DocumentUploadResponse
from app.services.ingestion_service import ingest_document
from app.rag.document_validator import (
    SUPPORTED_EXTENSIONS,
    MAX_FILE_SIZE_MB
)

from fastapi import Query

from app.api.schemas import DocumentResponse
from app.db.document_repository import list_documents

from fastapi import Path as PathParam
from uuid import UUID

from app.api.schemas import DocumentDeleteResponse
from app.services.document_service import delete_document


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post("/upload", response_model=DocumentUploadResponse)
def upload_document(
    file: UploadFile = File(...),
    department: str = Form("IT")
):

    logger.info("Received document upload request")

    # Validate department
    department = department.strip()

    if not department:
        raise HTTPException(
            status_code=422,
            detail="Department cannot be empty"
        )

    # Extract and validate file name
    filename = Path((file.filename or "").replace("\\", "/")).name

    if not filename or Path(filename).suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Unsupported file type"
        )

    # Define maximum file size
    max_size = MAX_FILE_SIZE_MB * 1024 * 1024

    # Create temporary directory
    with TemporaryDirectory() as temp_dir:

        file_path = Path(temp_dir) / filename

        # Save uploaded file in chunks
        total_size = 0

        with file_path.open("wb") as buffer:

            while chunk := file.file.read(1024 * 1024):

                total_size += len(chunk)

                if total_size > max_size:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds maximum allowed size"
                    )

                buffer.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="File is empty"
            )

        # Execute existing ingestion pipeline
        result = ingest_document(
            file_path=str(file_path),
            department=department
        )

    logger.info("Document upload completed")

    return DocumentUploadResponse(**result)


@router.get("", response_model=list[DocumentResponse])
def get_documents(
    department: str = Query(
        default="IT",
        min_length=1,
        max_length=100,
        pattern=r"\S"
    ),
    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),
    offset: int = Query(
        default=0,
        ge=0
    )
):

    logger.info("Received list documents request")

    documents = list_documents(
        department=department,
        limit=limit,
        offset=offset
    )

    return documents


@router.delete(
    "/{document_id}",
    response_model=DocumentDeleteResponse
)
def delete_document_endpoint(
    document_id: UUID = PathParam(
        ...,
        description="Unique document identifier"
    ),
    department: str = Query(
        default="IT",
        min_length=1,
        max_length=100,
        pattern=r"\S"
    )
):

    logger.info("Received document deletion request")

    try:

        result = delete_document(
            document_id=str(document_id),
            department=department
        )

        return result

    except FileNotFoundError as exc:

        raise HTTPException(
            status_code=404,
            detail="Document not found"
        ) from exc

    except ValueError as exc:

        if str(exc) != "Cannot delete a document currently being processed":
            raise

        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc