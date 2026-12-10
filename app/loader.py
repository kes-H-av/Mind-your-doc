from pathlib import Path

import pymupdf

from app.chunker import chunk_text


def load_document(pdf_path, max_chars=500, overlap_sentences=1):
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF documents are supported")

    all_chunks = []

    with pymupdf.open(pdf_path) as document:
        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text")
            chunks = chunk_text(
                text,
                max_chars=max_chars,
                overlap_sentences=overlap_sentences,
            )

            for chunk_number, chunk in enumerate(chunks, start=1):
                all_chunks.append({
                    "document": pdf_path.name,
                    "page": page_number,
                    "chunk": chunk_number,
                    "text": chunk,
                })

    return all_chunks


if __name__ == "__main__":
    from app.config import DOCUMENTS_DIR

    pdf_path = DOCUMENTS_DIR / "FDE Assignment A_Keshav Kumar.pdf"
    chunks = load_document(pdf_path)

    for item in chunks:
        print("\n--- Chunk ---")
        print("Document:", item["document"])
        print("Page:", item["page"])
        print("Chunk:", item["chunk"])
        print("Text:", item["text"])
