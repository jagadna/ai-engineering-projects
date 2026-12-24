from pydantic import BaseModel, Field, ConfigDict
from typing import Literal
from datetime import datetime

class ChatRequest(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(
        min_length=1,
        max_length=2000,
        description="User's IT support question"
    )

    department: str = Field(
        default="IT",
        min_length=1,
        max_length=100,
        description="Department for document retrieval"
    )

    web_search_allowed: bool = Field(
        default=False,
        description="Whether the user requests external web search"
    )


class CitationResponse(BaseModel):

    reference: int
    source_type: str
    file_name: str | None = None
    title: str | None = None
    url: str | None = None
    page: int | None = None
    chunk_id: str | None = None


class ChatResponse(BaseModel):

    question: str
    answer: str
    route: str
    citations: list[CitationResponse] = Field(default_factory=list)
    retry_count: int


class DocumentUploadResponse(BaseModel):

    document_id: str

    file_name: str | None = None

    department: str | None = None

    total_documents: int | None = None

    total_chunks: int | None = None

    status: Literal["success", "duplicate", "processing"]


class DocumentResponse(BaseModel):

    document_id: str

    file_name: str

    department: str

    status: Literal["processing", "indexed", "failed"]

    total_chunks: int

    created_at: datetime


class DocumentDeleteResponse(BaseModel):

    document_id: str

    file_name: str

    department: str

    status: Literal["deleted"]