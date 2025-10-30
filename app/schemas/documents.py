"""Pydantic schemas for document-related API endpoints."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    """Document metadata schema."""

    filename: str = Field(..., description="Original filename")
    file_size: int = Field(..., description="File size in bytes")
    mime_type: str = Field(..., description="MIME type of the document")
    uploaded_at: datetime = Field(default_factory=datetime.utcnow, description="Upload timestamp")


class DocumentResponse(BaseModel):
    """Document upload response schema."""

    document_id: str = Field(..., description="Unique document identifier")
    metadata: DocumentMetadata = Field(..., description="Document metadata")
    num_chunks: int = Field(..., description="Number of chunks created from document")
    message: str = Field(default="Document processed successfully")


class DocumentListItem(BaseModel):
    """Schema for document list item."""

    document_id: str = Field(..., description="Unique document identifier")
    filename: str = Field(..., description="Original filename")
    uploaded_at: datetime = Field(..., description="Upload timestamp")
    num_chunks: int = Field(..., description="Number of chunks")


class DocumentListResponse(BaseModel):
    """Schema for document list response."""

    documents: list[DocumentListItem] = Field(default_factory=list)
    total: int = Field(..., description="Total number of documents")


class DocumentDeleteResponse(BaseModel):
    """Schema for document deletion response."""

    document_id: str = Field(..., description="Deleted document identifier")
    message: str = Field(default="Document deleted successfully")
