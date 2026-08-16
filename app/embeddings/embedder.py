from sentence_transformers import SentenceTransformer
from app.loader import load_document

model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_embeddings(chunks):
    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(texts)

    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding

    return chunks


if __name__ == "__main__":
    pdf_path = "data/documents/FDE Assignment A_Keshav Kumar.pdf"

    chunks = load_document(pdf_path)

    chunks = generate_embeddings(chunks)

    print("Total chunks:", len(chunks))

    for chunk in chunks[:3]:
        print("\n--- Chunk ---")
        print("Page:", chunk["page"])
        print("Chunk:", chunk["chunk"])
        print("Text:", chunk["text"])
        print("Vector dimensions:", len(chunk["embedding"]))
        print("First 5 values:", chunk["embedding"][:5])