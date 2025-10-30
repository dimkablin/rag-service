"""Document processing service using Docling."""

import hashlib
from pathlib import Path
from typing import Optional

from llama_index.core import Document
from llama_index.readers.docling import DoclingReader


class DocumentProcessor:
    """Service for processing documents using Docling."""

    def __init__(self):
        """Initialize document processor with Docling reader."""
        self.reader = DoclingReader()

    async def process_document(
        self,
        file_path: Path,
        document_id: Optional[str] = None,
    ) -> list[Document]:
        """
        Process a document and convert it to LlamaIndex documents.

        Args:
            file_path: Path to the document file
            document_id: Optional custom document ID

        Returns:
            List of LlamaIndex Document objects

        Raises:
            ValueError: If file doesn't exist or format is unsupported
        """
        if not file_path.exists():
            raise ValueError(f"File not found: {file_path}")

        # Generate document ID if not provided
        if document_id is None:
            document_id = self._generate_document_id(file_path)

        # Load documents using DoclingReader
        # DoclingReader returns Document objects with text and metadata
        documents = self.reader.load_data(file_path=str(file_path))

        # Add custom metadata to all documents
        for doc in documents:
            doc.metadata.update({
                "document_id": document_id,
                "filename": file_path.name,
                "file_path": str(file_path),
            })

        return documents

    def _generate_document_id(self, file_path: Path) -> str:
        """
        Generate a unique document ID based on file content.

        Args:
            file_path: Path to the document file

        Returns:
            Hexadecimal hash string as document ID
        """
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            # Read file in chunks for memory efficiency
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()[:16]  # Use first 16 chars of hash

    def get_supported_extensions(self) -> list[str]:
        """
        Get list of supported file extensions.

        Returns:
            List of supported file extensions
        """
        # Docling supports PDF, DOCX, PPTX, HTML, images, and more
        return [
            ".pdf",
            ".docx",
            ".doc",
            ".pptx",
            ".ppt",
            ".html",
            ".htm",
            ".xml",
            ".md",
            ".txt",
        ]
