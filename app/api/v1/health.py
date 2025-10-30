"""API endpoints for health checks."""

import logging

from fastapi import APIRouter

from app.core.config import settings
from app.schemas.health import HealthResponse
from app.services.rag_service import get_rag_service

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.

    Returns the status of the service and its components.
    """
    components = {}

    # Check RAG service
    try:
        rag_service = get_rag_service()
        doc_count = await rag_service.get_document_count()
        components["rag_service"] = f"healthy ({doc_count} documents indexed)"
    except Exception as e:
        logger.error(f"RAG service health check failed: {e}")
        components["rag_service"] = f"unhealthy: {str(e)}"

    # Check embedding model
    try:
        rag_service = get_rag_service()
        if rag_service.embed_model:
            components["embedding_model"] = f"healthy ({settings.embedding_model_name})"
        else:
            components["embedding_model"] = "not initialized"
    except Exception as e:
        logger.error(f"Embedding model health check failed: {e}")
        components["embedding_model"] = f"unhealthy: {str(e)}"

    # Check LLM
    try:
        rag_service = get_rag_service()
        if rag_service.llm:
            components["llm"] = f"healthy ({settings.litellm_model})"
        else:
            components["llm"] = "not initialized"
    except Exception as e:
        logger.error(f"LLM health check failed: {e}")
        components["llm"] = f"unhealthy: {str(e)}"

    # Check vector store
    try:
        rag_service = get_rag_service()
        if rag_service.vector_store:
            components["vector_store"] = "healthy (ChromaDB)"
        else:
            components["vector_store"] = "not initialized"
    except Exception as e:
        logger.error(f"Vector store health check failed: {e}")
        components["vector_store"] = f"unhealthy: {str(e)}"

    # Determine overall status
    unhealthy_components = [k for k, v in components.items() if "unhealthy" in v]
    overall_status = "healthy" if not unhealthy_components else "degraded"

    return HealthResponse(
        status=overall_status,
        version=settings.app_version,
        components=components,
    )
