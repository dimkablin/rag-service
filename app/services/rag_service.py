"""RAG service integrating LlamaIndex, BGE-M3 embeddings, and LiteLLM."""

import logging
from pathlib import Path
from typing import Optional

from llama_index.core import (
    Settings,
    StorageContext,
    VectorStoreIndex,
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import Document, NodeWithScore, QueryBundle
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.litellm import LiteLLM
from llama_index.vector_stores.chroma import ChromaVectorStore
import chromadb

from app.core.config import settings

logger = logging.getLogger(__name__)


class RAGService:
    """Service for RAG operations using LlamaIndex."""

    def __init__(self):
        """Initialize RAG service with embeddings, LLM, and vector store."""
        self._setup_embedding_model()
        self._setup_llm()
        self._setup_vector_store()
        self._setup_node_parser()
        self.index: Optional[VectorStoreIndex] = None

    def _setup_embedding_model(self):
        """Configure BGE-M3 embedding model."""
        logger.info(f"Loading embedding model: {settings.embedding_model_name}")

        self.embed_model = HuggingFaceEmbedding(
            model_name=settings.embedding_model_name,
            device=settings.embedding_model_device,
            embed_batch_size=settings.embedding_batch_size,
        )

        # Set global embedding model
        Settings.embed_model = self.embed_model
        logger.info("Embedding model loaded successfully")

    def _setup_llm(self):
        """Configure LiteLLM for generation."""
        logger.info(f"Configuring LiteLLM with base URL: {settings.litellm_base_url}")

        self.llm = LiteLLM(
            model=settings.litellm_model,
            api_base=settings.litellm_base_url,
            api_key=settings.litellm_api_key,
            temperature=0.1,
        )

        # Set global LLM
        Settings.llm = self.llm
        logger.info("LLM configured successfully")

    def _setup_vector_store(self):
        """Initialize ChromaDB vector store."""
        logger.info(f"Initializing vector store at: {settings.vector_store_path}")

        # Create ChromaDB client
        self.chroma_client = chromadb.PersistentClient(
            path=str(settings.vector_store_path)
        )

        # Get or create collection
        self.chroma_collection = self.chroma_client.get_or_create_collection(
            name=settings.vector_collection_name
        )

        # Create ChromaVectorStore
        self.vector_store = ChromaVectorStore(
            chroma_collection=self.chroma_collection
        )

        logger.info("Vector store initialized successfully")

    def _setup_node_parser(self):
        """Configure node parser for chunking."""
        self.node_parser = SentenceSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )

        # Set global node parser
        Settings.node_parser = self.node_parser

    async def index_documents(self, documents: list[Document]) -> int:
        """
        Index documents into the vector store.

        Args:
            documents: List of LlamaIndex Document objects

        Returns:
            Number of nodes (chunks) created
        """
        logger.info(f"Indexing {len(documents)} documents")

        # Create storage context
        storage_context = StorageContext.from_defaults(
            vector_store=self.vector_store
        )

        # Create or update index
        if self.index is None:
            self.index = VectorStoreIndex.from_documents(
                documents,
                storage_context=storage_context,
                show_progress=True,
            )
        else:
            # Add documents to existing index
            for doc in documents:
                self.index.insert(doc, storage_context=storage_context)

        # Count nodes
        nodes = self.node_parser.get_nodes_from_documents(documents)
        logger.info(f"Indexed {len(nodes)} nodes from {len(documents)} documents")

        return len(nodes)

    async def query(
        self,
        query_text: str,
        top_k: Optional[int] = None,
    ) -> tuple[str, list[NodeWithScore]]:
        """
        Query the RAG system.

        Args:
            query_text: User query
            top_k: Number of top similar chunks to retrieve

        Returns:
            Tuple of (answer, source_nodes)
        """
        if self.index is None:
            # Try to load existing index
            await self._load_index()

        if self.index is None:
            raise ValueError("No documents indexed. Please upload documents first.")

        # Use provided top_k or default from settings
        k = top_k or settings.similarity_top_k

        logger.info(f"Querying with top_k={k}: {query_text}")

        # Create query engine
        query_engine = self.index.as_query_engine(
            similarity_top_k=k,
            response_mode=settings.response_mode,
        )

        # Execute query
        response = await query_engine.aquery(query_text)

        # Extract source nodes
        source_nodes = response.source_nodes if hasattr(response, 'source_nodes') else []

        logger.info(f"Query completed with {len(source_nodes)} source nodes")

        return str(response), source_nodes

    async def _load_index(self):
        """Load existing index from vector store."""
        try:
            logger.info("Attempting to load existing index")
            storage_context = StorageContext.from_defaults(
                vector_store=self.vector_store
            )
            self.index = VectorStoreIndex.from_vector_store(
                vector_store=self.vector_store,
                storage_context=storage_context,
            )
            logger.info("Existing index loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load existing index: {e}")
            self.index = None

    async def delete_document(self, document_id: str) -> bool:
        """
        Delete document from index by document_id.

        Args:
            document_id: Document identifier

        Returns:
            True if document was deleted, False otherwise
        """
        if self.index is None:
            await self._load_index()

        if self.index is None:
            return False

        try:
            # Get docstore
            docstore = self.index.docstore

            # Find and delete all nodes with matching document_id
            deleted_count = 0
            for node_id in list(docstore.docs.keys()):
                node = docstore.get_node(node_id)
                if node.metadata.get("document_id") == document_id:
                    docstore.delete_document(node_id)
                    # Also delete from vector store
                    self.chroma_collection.delete(ids=[node_id])
                    deleted_count += 1

            logger.info(f"Deleted {deleted_count} nodes for document {document_id}")
            return deleted_count > 0
        except Exception as e:
            logger.error(f"Error deleting document {document_id}: {e}")
            return False

    async def get_document_count(self) -> int:
        """
        Get count of unique documents in the index.

        Returns:
            Number of unique documents
        """
        if self.index is None:
            await self._load_index()

        if self.index is None:
            return 0

        # Get unique document IDs from docstore
        document_ids = set()
        for node_id in self.index.docstore.docs.keys():
            node = self.index.docstore.get_node(node_id)
            doc_id = node.metadata.get("document_id")
            if doc_id:
                document_ids.add(doc_id)

        return len(document_ids)


# Global RAG service instance
_rag_service: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    """
    Get or create global RAG service instance.

    Returns:
        RAGService instance
    """
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service
