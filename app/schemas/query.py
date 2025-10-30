"""Pydantic schemas for query-related API endpoints."""

from typing import Optional

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """Query request schema."""

    query: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User query text"
    )
    top_k: Optional[int] = Field(
        default=None,
        ge=1,
        le=20,
        description="Number of top similar chunks to retrieve (overrides default)"
    )
    include_sources: bool = Field(
        default=True,
        description="Whether to include source documents in response"
    )


class SourceNode(BaseModel):
    """Schema for source document chunk."""

    text: str = Field(..., description="Chunk text content")
    score: float = Field(..., description="Similarity score")
    document_id: Optional[str] = Field(None, description="Source document ID")
    filename: Optional[str] = Field(None, description="Source filename")
    page: Optional[int] = Field(None, description="Page number (if applicable)")


class QueryResponse(BaseModel):
    """Query response schema."""

    query: str = Field(..., description="Original query text")
    answer: str = Field(..., description="Generated answer")
    sources: Optional[list[SourceNode]] = Field(
        default=None,
        description="Source chunks used for answer generation"
    )
    metadata: dict = Field(
        default_factory=dict,
        description="Additional metadata about the query processing"
    )
