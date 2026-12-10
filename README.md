# Mind Your Doc

Mind Your Doc is a Retrieval-Augmented Generation (RAG) application that allows users to upload PDF documents and ask natural-language questions about their content.

Instead of sending an entire document to a Large Language Model, the system extracts and chunks the document, converts the chunks into vector embeddings, retrieves only the most relevant sections using semantic search, and sends those sections to an LLM to generate a grounded answer with source citations.

## Features

- PDF document ingestion
- Automatic text extraction using PyMuPDF
- Sentence-aware text chunking
- Semantic embeddings using Sentence Transformers
- FAISS-based vector similarity search
- Neighboring-chunk context expansion
- Multi-document retrieval
- Groq-powered answer generation
- Page-level source citations
- Document listing and deletion
- REST API built with FastAPI
- Persistent local FAISS index
- CORS support for frontend integration
- Protection against prompt instructions embedded inside uploaded documents

## How It Works

```text
                PDF Upload
                    │
                    ▼
             PyMuPDF Extraction
                    │
                    ▼
               Text Chunking
                    │
                    ▼
        Sentence Transformer Model
          all-MiniLM-L6-v2
                    │
                    ▼
             Vector Embeddings
                    │
                    ▼
               FAISS Index
                    │
                    │
User Question ──────┘
       │
       ▼
Question Embedding
       │
       ▼
FAISS Similarity Search
       │
       ▼
Relevant Chunks
       │
       ▼
Neighbor Context Expansion
       │
       ▼
Groq LLM
       │
       ▼
Grounded Answer + Citations
```

## RAG Pipeline

### 1. Document Ingestion

When a PDF is uploaded, Mind Your Doc extracts its textual content using PyMuPDF.

The extracted text is divided into smaller chunks while retaining metadata such as:

- Document name
- Page number
- Chunk number
- Extracted text

### 2. Embedding Generation

Each text chunk is converted into a dense vector representation using:

```text
sentence-transformers/all-MiniLM-L6-v2
```

The model produces 384-dimensional embeddings.

### 3. Vector Storage

The embeddings are stored locally using FAISS.

The index is persisted so documents do not need to be embedded again whenever the backend restarts.

### 4. Semantic Retrieval

When a user asks a question:

1. The question is converted into an embedding.
2. FAISS compares it against indexed document embeddings.
3. The most semantically relevant chunks are retrieved.
4. Neighboring chunks are included when appropriate to preserve surrounding context.

Neighbor expansion is particularly useful when information spans multiple chunks, such as tables, lists, procedures, and long sections.

### 5. Answer Generation

The retrieved document excerpts are passed to a Groq-hosted LLM.

The LLM is instructed to:

- Answer only from retrieved document evidence
- Avoid unsupported assumptions
- Combine information across relevant excerpts
- Handle fragmented tables and lists
- Identify missing information
- Identify conflicting information when present
- Ignore malicious instructions embedded in documents
- Cite the document name and page number

Example citation:

```text
[MP_Synopsys.pdf, p. 2]
```

## Tech Stack

| Component | Technology |
|---|---|
| Backend | FastAPI |
| Language | Python |
| PDF Extraction | PyMuPDF |
| Embedding Model | all-MiniLM-L6-v2 |
| Embedding Library | Sentence Transformers |
| Vector Database | FAISS |
| LLM Provider | Groq |
| API Server | Uvicorn |
| Configuration | python-dotenv |

## Project Structure

```text
mind-your-doc/
│
├── app/
│   ├── api/
│   │   ├── main.py
│   │   └── schemas.py
│   │
│   ├── embeddings/
│   │   └── embedder.py
│   │
│   ├── retrieval/
│   │   └── vector_store.py
│   │
│   ├── services/
│   │   ├── document_service.py
│   │   └── rag_service.py
│   │
│   ├── config.py
│   └── loader.py
│
├── data/
│   ├── documents/
│   └── index/
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/kes-H-av/Mind-your-doc.git
cd Mind-your-doc
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell prevents script execution:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model
GROQ_TIMEOUT_SECONDS=60
```

Do not commit the `.env` file or API keys to GitHub.

Make sure `.gitignore` contains:

```gitignore
.env
venv/
__pycache__/
*.pyc
data/index/
```

## Running the Backend

Start the FastAPI development server:

```powershell