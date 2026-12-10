# Mind Your Doc — Backend

A hybrid document question-answering backend. It extracts text from PDFs, creates sentence-aware chunks, embeds the chunks locally with `all-MiniLM-L6-v2`, stores normalized vectors in FAISS, retrieves relevant passages locally, and sends only those passages to the Gemini API to draft an answer.

Document extraction, embeddings, vector storage, and retrieval remain local. Only the retrieved text passages and the user question are sent to Google Gemini for answer generation. The first embedding-model use downloads the model from Hugging Face; subsequent runs use the local cache.

## 1. Project structure

```text
mind-your-doc/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   └── schemas.py
│   ├── embeddings/
│   │   ├── __init__.py
│   │   └── embedder.py
│   ├── retrieval/
│   │   ├── __init__.py
│   │   └── vector_store.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── document_service.py
│   │   └── rag_service.py
│   ├── __init__.py
│   ├── config.py
│   ├── chunker.py
│   ├── ingest.py
│   └── loader.py
├── data/
│   ├── documents/
│   └── index/
├── requirements.txt
└── .env.example
```

## 2. Install Python dependencies

Open PowerShell in the project root and activate the existing virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Use `python -m pip`, rather than `pip`, to ensure packages install into the active Python environment.

Copy `.env.example` to `.env` in the project root if you need to change settings. The application loads `.env` automatically. Set `GEMINI_API_KEY` to your key from Google AI Studio. `GEMINI_MODEL` controls the generation model.

## 3. Configure Gemini API

Create an API key in [Google AI Studio](https://aistudio.google.com/app/apikey). Copy `.env.example` to `.env` in the project root and set:

```env
GEMINI_API_KEY=your_actual_api_key
GEMINI_MODEL=gemini-3.8-flash
GEMINI_TIMEOUT_SECONDS=120
```

Keep `.env` private and do not commit it to Git. The backend uses the official `google-genai` Python SDK. Gemini is used only for answer generation; embeddings and FAISS retrieval remain local.

## 4. Put PDFs in the documents folder

Copy PDFs into:

```text
data/documents/
```

For the current test, keep the existing file there:

```text
FDE Assignment A_Keshav Kumar.pdf
```

The loader preserves the source filename, 1-based PDF page number, and chunk number in every chunk record. The saved metadata is used to return source references with answers.

## 5. Build the index

From the project root, with the virtual environment active:

```powershell
python -m app.ingest
```

This processes every PDF in `data/documents`. It creates these persistent files:

```text
data/index/vectors.faiss
data/index/vectors.npy
data/index/chunks.json
```

Re-running ingestion for a document with the same filename replaces its previous chunks instead of duplicating them. Keep the three index files together. If you delete them, run ingestion again to rebuild the index.

## 6. Start the API

In the project root:

```powershell
python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8000 --reload
```

The API is available at:

- Health: http://127.0.0.1:8000/api/health
- Interactive API docs: http://127.0.0.1:8000/docs

Keep this terminal running while using the frontend.

## 7. API contract for the frontend

### Health check

`GET /api/health`

Returns API status, the number of indexed chunks, whether a Gemini API key is configured, and the configured Gemini model. This check does not make a billable Gemini generation request.

### List indexed documents

`GET /api/documents`

Example response:

```json
{
  "documents": [
    {
      "document": "FDE Assignment A_Keshav Kumar.pdf",
      "chunks": 18,
      "pages_with_text": 6
    }
  ]
}
```

The example numbers are illustrative; actual values depend on the PDF.

### Upload and index a PDF

`POST /api/documents/ingest`

Content type: `multipart/form-data`

Field name: `file`

The endpoint saves the PDF in `data/documents`, extracts and chunks it, embeds the chunks, and updates the FAISS index. Maximum upload size defaults to 30 MB.

### Search retrieved passages without generating an answer

`POST /api/search`

Request:

```json
{
  "query": "How does the claim review process work?",
  "top_k": 4
}
```

Returns matching passages with their document, page, chunk, similarity score, and text. `top_k` can be from 1 to 10.

### Ask a question

`POST /api/chat`

Request:

```json
{
  "question": "How does the claim review process work?",
  "top_k": 4
}
```

Response shape:

```json
{
  "answer": "The answer generated from the retrieved excerpts... [FDE Assignment A_Keshav Kumar.pdf, p. 2]",
  "sources": [
    {
      "document": "FDE Assignment A_Keshav Kumar.pdf",
      "page": 2,
      "chunk": 3,
      "score": 0.72,
      "text": "The retrieved passage..."
    }
  ],
  "model": "gemini-3.8-flash"
}
```

The example is illustrative, not a claim about the contents of the current PDF.

### Delete a document

`DELETE /api/documents/{document_name}`

Removes that document's chunks from the index and deletes the PDF file from `data/documents`.

## 8. Useful implementation details

- `all-MiniLM-L6-v2` generates 384-dimensional sentence embeddings.
- FAISS uses `IndexFlatIP`. Vectors and query embeddings are L2-normalized, so the inner product is cosine similarity.
- `vectors.faiss` is the searchable index; `vectors.npy` keeps normalized vectors available for rebuilding the index when a document is replaced or deleted; `chunks.json` keeps vector-to-source metadata aligned.
- The document index persists across API restarts.
- The answer model is called through the official `google-genai` Python SDK. Only retrieved passages and the current question are sent to Gemini.
- The answer prompt tells the model to use only retrieved document excerpts, cite document/page references, and state when the answer is not present. Retrieval sources are also returned separately so the frontend can show evidence.
- The backend is local-development software. Before exposing it to a network, add authentication, upload scanning, stricter file limits, and production deployment controls.

## 9. Troubleshooting

**`ModuleNotFoundError: No module named 'app'`**

Run commands from the project root, not from inside `app` or one of its subfolders.

**Gemini API key is not configured**

Add `GEMINI_API_KEY` to the project-root `.env` file and restart the API.

**The API starts but chat returns a 503**

Check the error returned by `/api/chat`, confirm the Gemini API key is valid, and verify that the configured model is available to your Google AI Studio project. `GET /api/health` confirms whether a key is configured; it does not validate the key with a live API request.

**A PDF produces no chunks**

It may be image-only/scanned. This backend currently extracts selectable PDF text; OCR is not included in this version.

**You changed the embedding model**

Do not mix vectors created by different embedding models. Delete the contents of `data/index` and re-run `python -m app.ingest` after changing the embedding model or its dimensions.
