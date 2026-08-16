import pymupdf
from chunker import chunk_text


pdf_path = "data/documents/FDE Assignment A_Keshav Kumar.pdf"

document = pymupdf.open(pdf_path)

all_chunks = []

for page_number, page in enumerate(document):
    text = page.get_text()

    chunks = chunk_text(text, max_chars=500, overlap_sentences=1)

    for chunk_number, chunk in enumerate(chunks):
        chunk_data = {
            "document": "FDE Assignment A_Keshav Kumar.pdf",
            "page": page_number + 1,
            "chunk": chunk_number + 1,
            "text": chunk
        }

        all_chunks.append(chunk_data)

document.close()

for chunk in all_chunks:
    print("\n--- Chunk ---")
    print("Document:", chunk["document"])
    print("Page:", chunk["page"])
    print("Chunk:", chunk["chunk"])
    print("Text:", chunk["text"])