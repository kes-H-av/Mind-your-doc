from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import (
    ALLOWED_ORIGINS,
    DOCUMENTS_DIR,
    GROQ_API_KEY,
    GROQ_MODEL,
    MAX_UPLOAD_MB,
)
from app.api.schemas import ChatRequest, SearchRequest
from app.services.document_service import DocumentService
from app.services.rag_service import GroqError, RAGService

app = FastAPI(
    title="Mind Your Doc API",
    description="Local PDF retrieval with sentence-transformers and FAISS, with Groq API answer generation.",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

document_service = DocumentService()
rag_service = RAGService(document_service)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "indexed_chunks": document_service.store.size,
        "groq": "configured" if GROQ_API_KEY else "not_configured",
        "configured_model": GROQ_MODEL,
        "api_key_configured": bool(GROQ_API_KEY),
    }


@app.get("/api/documents")
def list_documents():
    return {"documents": document_service.list_documents()}


@app.post("/api/documents/ingest")
def ingest_document(file: UploadFile = File(...)):
    original_name = file.filename or ""
    safe_name = Path(original_name).name

    if not safe_name or Path(safe_name).suffix.lower() != ".pdf":
        raise HTTPException(status_code=400, detail="Upload a PDF file")

    content = file.file.read()
    max_bytes = MAX_UPLOAD_MB * 1024 * 1024

    if len(content) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds the {MAX_UPLOAD_MB} MB upload limit",
        )

    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty")

    destination = DOCUMENTS_DIR / safe_name
    destination.write_bytes(content)

    try:
        result = document_service.ingest_pdf(destination)
    except (ValueError, FileNotFoundError) as error:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail=str(error)) from error
    except Exception as error:
        destination.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail=f"Document indexing failed: {error}",
        ) from error

    return {"message": "Document indexed successfully", **result}


@app.delete("/api/documents/{document_name}")
def delete_document(document_name: str):
    safe_name = Path(document_name).name

    if safe_name != document_name:
        raise HTTPException(status_code=400, detail="Invalid document name")

    removed = document_service.remove_document(safe_name)

    if removed == 0:
        raise HTTPException(
            status_code=404,
            detail="Document was not found in the index",
        )

    file_path = DOCUMENTS_DIR / safe_name
    file_path.unlink(missing_ok=True)

    return {
        "message": "Document removed",
        "document": safe_name,
        "chunks_removed": removed,
    }


@app.post("/api/search")
def search_documents(request: SearchRequest):
    try:
        results = document_service.search(request.query, request.top_k)
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {error}",
        ) from error

    return {
        "query": request.query,
        "results": results,
    }


@app.post("/api/chat")
def chat(request: ChatRequest):
    try:
        return rag_service.answer(request.question, request.top_k)
    except GroqError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Question answering failed: {error}",
        ) from error


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )