"""Pydantic schemas for health check endpoint."""

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health check response schema."""

    status: str = Field(default="healthy", description="Service health status")
    version: str = Field(..., description="Application version")
    components: dict[str, str] = Field(
        default_factory=dict,
        description="Status of individual components"
    )
