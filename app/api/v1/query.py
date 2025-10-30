"""API endpoints for querying documents."""

import logging

from fastapi import APIRouter, HTTPException, status

from app.schemas.query import QueryRequest, QueryResponse, SourceNode
from app.services.rag_service import get_rag_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/query", tags=["query"])

# Initialize RAG service
rag_service = get_rag_service()


@router.post("", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Query indexed documents using RAG.

    The system will:
    1. Retrieve relevant document chunks using semantic search
    2. Generate an answer using the LLM based on retrieved context
    3. Return the answer along with source documents (if requested)
    """
    try:
        logger.info(f"Received query: {request.query}")

        # Execute RAG query
        answer, source_nodes = await rag_service.query(
            query_text=request.query,
            top_k=request.top_k,
        )

        # Convert source nodes to response format
        sources = None
        if request.include_sources and source_nodes:
            sources = [
                SourceNode(
                    text=node.node.get_content(),
                    score=node.score if hasattr(node, 'score') else 0.0,
                    document_id=node.node.metadata.get("document_id"),
                    filename=node.node.metadata.get("filename"),
                    page=node.node.metadata.get("page_number"),
                )
                for node in source_nodes
            ]

        # Prepare metadata
        metadata = {
            "num_sources": len(source_nodes) if source_nodes else 0,
            "top_k": request.top_k or rag_service.index.service_context.similarity_top_k
            if rag_service.index
            else 5,
        }

        return QueryResponse(
            query=request.query,
            answer=answer,
            sources=sources,
            metadata=metadata,
        )

    except ValueError as e:
        # Handle case when no documents are indexed
        logger.warning(f"Query failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Error processing query: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process query: {str(e)}",
        )
