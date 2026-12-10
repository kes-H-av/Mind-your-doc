import re


def split_into_sentences(text):
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return [sentence.strip() for sentence in sentences if sentence.strip()]


def _split_long_sentence(sentence, max_chars):
    return [
        sentence[start:start + max_chars].strip()
        for start in range(0, len(sentence), max_chars)
        if sentence[start:start + max_chars].strip()
    ]


def chunk_text(text, max_chars=500, overlap_sentences=1):
    if not text or not text.strip():
        return []
    if max_chars < 1:
        raise ValueError("max_chars must be at least 1")
    if overlap_sentences < 0:
        raise ValueError("overlap_sentences cannot be negative")

    sentences = split_into_sentences(text)
    chunks = []
    current_chunk = []

    for sentence in sentences:
        if len(sentence) > max_chars:
            if current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk = []
            chunks.extend(_split_long_sentence(sentence, max_chars))
            continue

        current_text = " ".join(current_chunk)
        candidate = f"{current_text} {sentence}".strip()

        if len(candidate) <= max_chars:
            current_chunk.append(sentence)
            continue

        if current_chunk:
            chunks.append(" ".join(current_chunk))

        overlap = current_chunk[-overlap_sentences:] if overlap_sentences else []
        while overlap and len(" ".join(overlap + [sentence])) > max_chars:
            overlap = overlap[1:]
        current_chunk = overlap + [sentence]

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks
