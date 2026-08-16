import re


def split_into_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [sentence.strip() for sentence in sentences if sentence.strip()]


def chunk_text(text, max_chars=500, overlap_sentences=1):
    sentences = split_into_sentences(text)

    chunks = []
    current_chunk = []

    for sentence in sentences:
        current_text = " ".join(current_chunk)

        if len(current_text) + len(sentence) + 1 <= max_chars:
            current_chunk.append(sentence)
        else:
            if current_chunk:
                chunks.append(" ".join(current_chunk))

            current_chunk = current_chunk[-overlap_sentences:] + [sentence]

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks


text = """
The company provides insurance coverage for eligible claims.
Claims must be submitted with the required documentation.
Duplicate claims are flagged during the decision stage.
Suspicious claims are routed for further investigation.
The payment team reviews approved claims.
"""

chunks = chunk_text(text, max_chars=100, overlap_sentences=1)

for i, chunk in enumerate(chunks):
    print(f"\n--- Chunk {i + 1} ---")
    print(chunk)