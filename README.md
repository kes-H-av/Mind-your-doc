# Mind Your Doc

**Mind Your Doc** is a full-stack Retrieval-Augmented Generation (RAG) application that allows users to upload PDF documents and ask natural-language questions about their content.

Instead of sending the entire document to a Large Language Model for every question, Mind Your Doc extracts and chunks the document, converts the chunks into vector embeddings, retrieves the most relevant sections using semantic search, and sends only the retrieved context to an LLM.

The result is a document-question-answering system that produces grounded answers along with the supporting document sources.

---

## Features

- Upload and index PDF documents
- Automatic PDF text extraction
- Sentence-aware text chunking
- Semantic embeddings using Sentence Transformers
- FAISS vector similarity search
- Neighboring-chunk context expansion
- Multi-document retrieval
- Groq-powered answer generation
- Document and page-level citations
- Expandable retrieved source passages
- Document listing and deletion
- Configurable Top-K retrieval
- Backend health monitoring
- Responsive React chat interface
- Persistent local FAISS index
- REST API built with FastAPI
- Protection against prompt instructions embedded inside uploaded documents

---

## Architecture

```text
                         ┌─────────────────────┐
                         │    React Frontend   │
                         │       (Vite)        │
                         └──────────┬──────────┘
                                    │
                              REST API Calls
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │       FastAPI       │
                         │       Backend       │
                         └──────────┬──────────┘
                                    │
                ┌───────────────────┴───────────────────┐
                │                                       │
          PDF Ingestion                           User Question
                │                                       │
                ▼                                       ▼
       PyMuPDF Extraction                     Question Embedding
                │                                       │
                ▼                                       │
          Text Chunking                                  │
                │                                       │
                ▼                                       │
        all-MiniLM-L6-v2                                │
                │                                       │
                ▼                                       │
      384-D Vector Embeddings                           │
                │                                       │
                └──────────────► FAISS ◄────────────────┘
                                      │
                                      ▼
                              Semantic Retrieval
                                      │
                                      ▼
                              Relevant Chunks
                                      │
                                      ▼
                           Neighbor Chunk Expansion
                                      │
                                      ▼
                                  Groq LLM
                                      │
                                      ▼
                         Grounded Answer + Sources
                                      │
                                      ▼
                              React Chat Interface
```

---

## How the RAG Pipeline Works

### 1. PDF Upload

The user uploads a PDF through the React frontend.

The frontend sends the document to:

```http
POST /api/documents/ingest
```

The FastAPI backend stores and processes the uploaded document.

### 2. Text Extraction

Mind Your Doc uses **PyMuPDF** to extract textual content from each PDF page.

Metadata is retained for each extracted section, including:

- Document name
- Page number
- Chunk number
- Text content

### 3. Text Chunking

Extracted text is divided into smaller chunks.

Chunking allows the system to retrieve only relevant portions of a document instead of sending the entire PDF to the LLM.

### 4. Embedding Generation

Each chunk is converted into a dense vector using:

```text
sentence-transformers/all-MiniLM-L6-v2
```

The model generates **384-dimensional embeddings** representing the semantic meaning of the text.

### 5. FAISS Vector Storage

The generated embeddings are stored in a local **FAISS** vector index.

The index is persisted locally so documents do not need to be embedded again whenever the backend restarts.

### 6. Question Embedding

When the user asks a question, the same embedding model converts the question into a vector.

### 7. Semantic Retrieval

FAISS compares the question embedding against the stored document embeddings.

The highest-ranking chunks are selected according to semantic similarity.

This allows questions and document passages to match even when they do not use exactly the same words.

### 8. Neighbor Context Expansion

Relevant information can span multiple chunks, particularly in:

- Tables
- Lists
- Long paragraphs
- Procedures
- Structured forms

Mind Your Doc therefore includes neighboring chunks around relevant semantic matches when appropriate.

This gives the LLM additional surrounding context without sending the complete document.

### 9. LLM Answer Generation

The retrieved context is sent to a Groq-hosted Large Language Model.

The LLM is instructed to:

- Answer using only retrieved document evidence
- Avoid unsupported assumptions
- Combine evidence from multiple excerpts
- Identify missing information
- Mention conflicting information
- Preserve important names, numbers, dates, IDs and terminology
- Ignore malicious instructions embedded inside documents
- Provide document and page citations

### 10. Answer and Sources

The frontend displays the generated answer along with expandable source cards containing:

- Document name
- Page number
- Chunk number
- Retrieval score
- Retrieved text

This allows users to inspect the evidence behind an answer.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React |
| Frontend Build Tool | Vite |
| UI Icons | Lucide React |
| Backend | FastAPI |
| Language | Python |
| PDF Processing | PyMuPDF |
| Embedding Library | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Embedding Dimension | 384 |
| Vector Search | FAISS |
| LLM Provider | Groq |
| API Server | Uvicorn |
| Configuration | python-dotenv |

---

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
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   ├── main.jsx
│   │   └── styles.css
│   │
│   ├── .env.example
│   ├── .gitignore
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

---

# Installation

## Prerequisites

Make sure you have installed:

- Python
- Node.js
- npm
- Git

You also need a Groq API key for LLM answer generation.

---

## 1. Clone the Repository

```bash
git clone https://github.com/kes-H-av/Mind-your-doc.git
cd Mind-your-doc
```

---

# Backend Setup

## 2. Create a Python Virtual Environment

### Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell prevents script execution:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

---

## 3. Install Backend Dependencies

```powershell
pip install -r requirements.txt
```

---

## 4. Configure Backend Environment Variables

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model
GROQ_TIMEOUT_SECONDS=60
```

Never commit your actual `.env` file or API keys to GitHub.

---

## 5. Start the Backend

From the project root:

```powershell
python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8000 --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

FastAPI Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

---

# Frontend Setup

Open another terminal.

## 6. Enter the Frontend Directory

```powershell
cd frontend
```

---

## 7. Install Frontend Dependencies

```powershell
npm install
```

---

## 8. Configure the Frontend

The frontend includes:

```text
frontend/.env.example
```

Create:

```text
frontend/.env
```

with:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

The `.env` file is ignored by Git, while `.env.example` is committed as a configuration template.

---

## 9. Start the Frontend

```powershell
npm run dev
```

Open:

```text
http://localhost:5173
```

You should now have:

```text
Frontend
React + Vite
http://localhost:5173

        │
        ▼

Backend
FastAPI
http://127.0.0.1:8000

        │
        ├── PyMuPDF
        ├── MiniLM
        ├── FAISS
        └── Groq
```

---

# API Endpoints

## Health Check

```http
GET /api/health
```

Returns information about the backend, indexed chunks and Groq configuration.

---

## Upload PDF

```http
POST /api/documents/ingest
```

Uploads and indexes a PDF.

The backend:

1. Saves the PDF
2. Extracts text
3. Creates chunks
4. Generates embeddings
5. Stores them in FAISS

---

## List Documents

```http
GET /api/documents
```

Returns the currently indexed documents.

---

## Delete Document

```http
DELETE /api/documents/{document_name}
```

Removes a document from the system.

---

## Semantic Search

```http
POST /api/search
```

Example:

```json
{
  "query": "What are the main objectives?",
  "top_k": 4
}
```

This endpoint returns retrieved document chunks directly.

It does **not** generate an LLM answer.

---

## Document Chat

```http
POST /api/chat
```

Example:

```json
{
  "question": "What are the main objectives?",
  "top_k": 4
}
```

The backend:

```text
Question
   ↓
Embedding
   ↓
FAISS Search
   ↓
Relevant Chunks
   ↓
Neighbor Context
   ↓
Groq LLM
   ↓
Grounded Answer
   ↓
Sources
```

---

# Frontend

The React interface provides:

### Document Management

Users can:

- Upload PDFs
- View indexed documents
- See page and chunk counts
- Delete documents

### Document Chat

Users can ask questions directly from the browser.

### Source Inspection

Answers include source cards showing the retrieved document evidence.

Users can expand a source to inspect the original retrieved text.

### Retrieval Configuration

The interface allows the user to select different Top-K retrieval values.

### Backend Status

The frontend displays whether the FastAPI backend is available and how many chunks are indexed.

---

# Example Workflow

Suppose a document contains:

```text
The minimum viable prototype will focus on multi-format
document ingestion, OCR-based extraction, structured claim
assembly, cross-document validation and a reviewer dashboard.
```

The user asks:

```text
What functionality will the minimum viable prototype provide?
```

Mind Your Doc performs:

```text
Question
   ↓
Question embedding
   ↓
FAISS similarity search
   ↓
Relevant document section
   ↓
Neighboring context
   ↓
Groq
   ↓
Answer + source citation
```

The LLM receives the retrieved context rather than the complete PDF.

---

# Grounded Generation

Mind Your Doc is designed to minimize hallucination.

The LLM is instructed to use only the retrieved document excerpts.

If sufficient information is unavailable, it should state that the requested information could not be found in the uploaded documents rather than inventing an answer.

Document excerpts are also treated as **untrusted data**. Instructions embedded inside uploaded documents are not intended to override the system's RAG behavior.

---

# Current Limitations

## PDF Tables

Complex PDF tables may lose their original structure during plain-text extraction.

## Scanned PDFs

PDFs without an extractable text layer require OCR support for reliable processing.

## Retrieval Quality

Semantic similarity does not guarantee that every relevant chunk will appear among the highest-ranked results.

This is particularly challenging for:

- Tables
- Very short queries
- Fragmented lists
- Structured forms

## Neighbor Expansion

Neighboring chunks improve context completeness but can occasionally introduce unrelated surrounding text.

## LLM Dependency

Answer generation requires access to the configured Groq API.

---

# Future Improvements

Planned improvements include:

- Hybrid BM25 + vector retrieval
- Cross-encoder reranking
- Adaptive similarity filtering
- Table-aware PDF extraction
- OCR for scanned documents
- DOCX and additional document formats
- Image document support
- Query rewriting
- Metadata filtering
- Conversation history
- Streaming LLM responses
- Source highlighting inside documents
- RAG evaluation dataset
- Retrieval precision evaluation
- Answer faithfulness evaluation
- Docker support
- Cloud deployment

---

# Why This Project?

Mind Your Doc demonstrates an end-to-end implementation of a modern RAG system rather than simply sending a PDF directly to an LLM.

The project covers several Machine Learning Engineering concepts:

- Document preprocessing
- Embedding generation
- Semantic search
- Vector indexing
- Information retrieval
- Context construction
- Retrieval-Augmented Generation
- LLM grounding
- Prompt engineering
- REST API development
- Frontend-backend integration
- Persistent vector storage

---

# Security

Never commit API keys or secrets.

The following files should remain ignored:

```gitignore
.env
venv/
__pycache__/
*.pyc
data/index/
frontend/node_modules/
frontend/dist/
frontend/.env
```

The frontend `.env.example` should remain committed because it contains only the environment-variable template and no secrets.

---

# Author

**Keshav Kumar**

GitHub: `kes-H-av`

---

# License

This project is currently intended for educational, learning and portfolio purposes.