"""API endpoints for document management."""

import logging
import shutil
from datetime import datetime
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.core.config import settings
from app.schemas.documents import (
    DocumentDeleteResponse,
    DocumentListResponse,
    DocumentMetadata,
    DocumentResponse,
)
from app.services.document_processor import DocumentProcessor
from app.services.rag_service import get_rag_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["documents"])

# Initialize services
document_processor = DocumentProcessor()
rag_service = get_rag_service()


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: Annotated[UploadFile, File(description="Document file to upload")],
):
    """
    Upload and index a document.

    Supports PDF, DOCX, TXT, HTML, and other formats supported by Docling.
    """
    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File extension '{file_ext}' not allowed. "
            f"Allowed: {', '.join(settings.allowed_extensions)}",
        )

    # Check file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning

    if file_size > settings.max_upload_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size: {settings.max_upload_size / (1024*1024):.0f}MB",
        )

    try:
        # Save uploaded file
        upload_time = datetime.utcnow()
        file_path = settings.documents_path / f"{upload_time.timestamp()}_{file.filename}"

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(f"File saved: {file_path}")

        # Process document with Docling
        documents = await document_processor.process_document(file_path)

        if not documents:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Failed to process document. No content extracted.",
            )

        # Get document ID from first document
        document_id = documents[0].metadata.get("document_id")

        # Index documents
        num_chunks = await rag_service.index_documents(documents)

        # Create metadata
        metadata = DocumentMetadata(
            filename=file.filename,
            file_size=file_size,
            mime_type=file.content_type or "application/octet-stream",
            uploaded_at=upload_time,
        )

        return DocumentResponse(
            document_id=document_id,
            metadata=metadata,
            num_chunks=num_chunks,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing document: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process document: {str(e)}",
        )
    finally:
        await file.close()


@router.get("", response_model=DocumentListResponse)
async def list_documents():
    """
    List all indexed documents.

    Returns a list of documents with metadata.
    """
    try:
        # For now, return count from RAG service
        # In production, you'd want to store metadata in a database
        document_count = await rag_service.get_document_count()

        return DocumentListResponse(
            documents=[],
            total=document_count,
        )

    except Exception as e:
        logger.error(f"Error listing documents: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list documents: {str(e)}",
        )


@router.delete("/{document_id}", response_model=DocumentDeleteResponse)
async def delete_document(document_id: str):
    """
    Delete a document from the index.

    Args:
        document_id: Unique identifier of the document to delete
    """
    try:
        deleted = await rag_service.delete_document(document_id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document {document_id} not found",
            )

        return DocumentDeleteResponse(document_id=document_id)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete document: {str(e)}",
        )
