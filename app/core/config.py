"""Application configuration using Pydantic Settings."""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application settings
    app_name: str = "RAG Service"
    app_version: str = "0.1.0"
    debug: bool = Field(default=False, description="Enable debug mode")

    # API settings
    api_v1_prefix: str = "/api/v1"
    host: str = Field(default="0.0.0.0", description="Host to bind the server")
    port: int = Field(default=8000, description="Port to bind the server")

    # LiteLLM settings
    litellm_base_url: str = Field(
        default="http://localhost:4000",
        description="Base URL for LiteLLM API"
    )
    litellm_api_key: str = Field(
        default="sk-litellm-master-key",
        description="API key for LiteLLM"
    )
    litellm_model: str = Field(
        default="gpt-4o-mini",
        description="LLM model to use for generation"
    )

    # Embedding model settings
    embedding_model_name: str = Field(
        default="BAAI/bge-m3",
        description="HuggingFace embedding model name"
    )
    embedding_model_device: str = Field(
        default="cpu",
        description="Device to run embedding model (cpu/cuda)"
    )
    embedding_batch_size: int = Field(
        default=32,
        description="Batch size for embedding generation"
    )

    # Vector store settings
    vector_store_path: Path = Field(
        default=Path("./data/vectorstore"),
        description="Path to ChromaDB vector store"
    )
    vector_collection_name: str = Field(
        default="documents",
        description="ChromaDB collection name"
    )

    # Document processing settings
    documents_path: Path = Field(
        default=Path("./data/documents"),
        description="Path to store uploaded documents"
    )
    chunk_size: int = Field(
        default=512,
        description="Size of text chunks for indexing"
    )
    chunk_overlap: int = Field(
        default=50,
        description="Overlap between consecutive chunks"
    )

    # Retrieval settings
    similarity_top_k: int = Field(
        default=5,
        description="Number of top similar chunks to retrieve"
    )
    response_mode: str = Field(
        default="compact",
        description="Response synthesis mode (compact/tree_summarize/simple_summarize)"
    )

    # File upload settings
    max_upload_size: int = Field(
        default=50 * 1024 * 1024,  # 50MB
        description="Maximum file upload size in bytes"
    )
    allowed_extensions: list[str] = Field(
        default=[".pdf", ".docx", ".doc", ".txt", ".html", ".md"],
        description="Allowed file extensions for upload"
    )

    def __init__(self, **kwargs):
        """Initialize settings and create necessary directories."""
        super().__init__(**kwargs)
        # Create directories if they don't exist
        self.documents_path.mkdir(parents=True, exist_ok=True)
        self.vector_store_path.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
