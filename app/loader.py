import pymupdf
from app.chunker import chunk_text


def load_document(pdf_path):
    document = pymupdf.open(pdf_path)

    all_chunks = []

    for page_number, page in enumerate(document):
        text = page.get_text()

        chunks = chunk_text(
            text,
            max_chars=500,
            overlap_sentences=1
        )

        for chunk_number, chunk in enumerate(chunks):
            chunk_data = {
                "document": pdf_path.split("/")[-1],
                "page": page_number + 1,
                "chunk": chunk_number + 1,
                "text": chunk
            }

            all_chunks.append(chunk_data)

    document.close()

    return all_chunks


if __name__ == "__main__":
    pdf_path = "data/documents/FDE Assignment A_Keshav Kumar.pdf"

    chunks = load_document(pdf_path)

    for chunk in chunks:
        print("\n--- Chunk ---")
        print("Document:", chunk["document"])
        print("Page:", chunk["page"])
        print("Chunk:", chunk["chunk"])
        print("Text:", chunk["text"])