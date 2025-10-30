# RAG Service

A production-ready Retrieval-Augmented Generation (RAG) service for document processing using:
- **Docling**: Advanced document parsing (PDF, DOCX, HTML, etc.)
- **LlamaIndex**: RAG framework for indexing and querying
- **BGE-M3**: Multilingual embedding model from BAAI
- **LiteLLM**: Unified LLM interface
- **ChromaDB**: Vector database for embeddings

## Features

- Document upload and processing (PDF, DOCX, TXT, HTML, MD)
- Semantic search using BGE-M3 embeddings
- Context-aware answer generation using LLM
- RESTful API with FastAPI
- Automatic document chunking and indexing
- Source attribution in responses

## Quick Start

### Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) package manager
- LiteLLM server running at http://localhost:4000

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd rag-service
```

2. Install dependencies:
```bash
uv sync
```

3. Create environment file:
```bash
cp .env.example .env
```

4. Edit `.env` and configure your settings:
```bash
LITELLM_BASE_URL=http://localhost:4000
LITELLM_API_KEY=sk-litellm-master-key
LITELLM_MODEL=gpt-4o-mini
```

### Running the Service

Development mode:
```bash
uv run fastapi dev app/main.py
```

Production mode:
```bash
uv run fastapi run app/main.py
```

The API will be available at:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Health Check

```bash
GET /health
```

Returns service status and component health.

### Upload Document

```bash
POST /api/v1/documents/upload
Content-Type: multipart/form-data

file: <document-file>
```

Uploads and indexes a document. Supported formats:
- PDF (.pdf)
- Word (.docx, .doc)
- Text (.txt, .md)
- HTML (.html, .htm)

Example with curl:
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@document.pdf"
```

### Query Documents

```bash
POST /api/v1/query
Content-Type: application/json

{
  "query": "Your question here",
  "top_k": 5,
  "include_sources": true
}
```

Performs RAG query and returns answer with sources.

Example with curl:
```bash
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the main topic of the documents?",
    "top_k": 5,
    "include_sources": true
  }'
```

### List Documents

```bash
GET /api/v1/documents
```

Returns list of indexed documents.

### Delete Document

```bash
DELETE /api/v1/documents/{document_id}
```

Deletes a document from the index.

## Configuration

All configuration is done through environment variables. See `.env.example` for available options.

Key settings:

| Variable | Default | Description |
|----------|---------|-------------|
| `LITELLM_BASE_URL` | http://localhost:4000 | LiteLLM API endpoint |
| `LITELLM_API_KEY` | sk-litellm-master-key | API key for LiteLLM |
| `EMBEDDING_MODEL_NAME` | BAAI/bge-m3 | HuggingFace embedding model |
| `CHUNK_SIZE` | 512 | Text chunk size for indexing |
| `SIMILARITY_TOP_K` | 5 | Number of chunks to retrieve |

## Project Structure

```
rag-service/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── documents.py    # Document endpoints
│   │       ├── query.py        # Query endpoints
│   │       └── health.py       # Health check
│   ├── core/
│   │   └── config.py           # Configuration
│   ├── schemas/
│   │   ├── documents.py        # Document schemas
│   │   ├── query.py            # Query schemas
│   │   └── health.py           # Health schemas
│   ├── services/
│   │   ├── document_processor.py  # Docling integration
│   │   └── rag_service.py         # RAG pipeline
│   └── main.py                 # FastAPI application
├── data/
│   ├── documents/              # Uploaded documents
│   └── vectorstore/            # ChromaDB storage
├── tests/                      # Unit tests
├── pyproject.toml              # Dependencies
├── .env.example                # Environment template
└── README.md
```

## Development

### Running Tests

```bash
uv run pytest
```

### Code Formatting

```bash
uv run black app/
uv run ruff check app/
```

## Docker

Build and run with Docker:

```bash
docker build -t rag-service .
docker run -p 8000:8000 --env-file .env rag-service
```

## Troubleshooting

### Embedding Model Download

On first run, BGE-M3 model (~2GB) will be downloaded from HuggingFace. This may take a few minutes.

### LiteLLM Connection

Ensure LiteLLM server is running and accessible:
```bash
curl http://localhost:4000/health
```

### Memory Requirements

- Minimum: 4GB RAM (CPU mode)
- Recommended: 8GB+ RAM
- For GPU: CUDA-compatible GPU with 4GB+ VRAM

## License

MIT License

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.
