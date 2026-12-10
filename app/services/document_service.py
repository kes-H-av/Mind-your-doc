from collections import defaultdict
from pathlib import Path
from threading import RLock

from app.config import EMBEDDING_DIMENSION, INDEX_DIR
from app.embeddings.embedder import Embedder
from app.loader import load_document
from app.retrieval.vector_store import VectorStore


class DocumentService:
    def __init__(self):
        self.embedder = Embedder()

        if self.embedder.dimension != EMBEDDING_DIMENSION:
            raise ValueError(
                f"Configured embedding dimension is {EMBEDDING_DIMENSION}, "
                f"but {self.embedder.dimension} was returned by the model"
            )

        self.store = VectorStore.load(
            INDEX_DIR,
            self.embedder.dimension,
        )

        self.lock = RLock()

    def ingest_pdf(self, pdf_path):
        pdf_path = Path(pdf_path)

        chunks = load_document(pdf_path)

        if not chunks:
            raise ValueError(
                "No extractable text was found in this PDF"
            )

        texts = [
            item["text"]
            for item in chunks
        ]

        embeddings = self.embedder.embed_documents(texts)

        with self.lock:
            self.store.replace_document(
                pdf_path.name,
                embeddings,
                chunks,
            )

            self.store.save(INDEX_DIR)

            total_chunks = self.store.size

        return {
            "document": pdf_path.name,
            "pages_with_text": len(
                {
                    item["page"]
                    for item in chunks
                }
            ),
            "chunks_indexed": len(chunks),
            "total_chunks_in_index": total_chunks,
        }

    def list_documents(self):
        with self.lock:
            grouped = defaultdict(
                lambda: {
                    "chunks": 0,
                    "pages": set(),
                }
            )

            for record in self.store.records:
                grouped[
                    record["document"]
                ]["chunks"] += 1

                grouped[
                    record["document"]
                ]["pages"].add(
                    record["page"]
                )

            return [
                {
                    "document": name,
                    "chunks": values["chunks"],
                    "pages_with_text": len(
                        values["pages"]
                    ),
                }
                for name, values
                in sorted(grouped.items())
            ]

    def remove_document(self, document_name):
        with self.lock:
            removed = self.store.remove_document(
                document_name
            )

            self.store.save(INDEX_DIR)

        return removed

    def search(self, query, top_k=4):
        query_embedding = self.embedder.embed_query(query)

        with self.lock:
            primary_results = self.store.search(
                query_embedding,
                top_k=top_k,
            )

            if not primary_results:
                return []

            expanded_results = []
            seen = set()

            for result in primary_results:
                document = result["document"]
                chunk_number = result["chunk"]

                for target_chunk in (
                    chunk_number - 1,
                    chunk_number,
                    chunk_number + 1,
                ):
                    key = (
                        document,
                        target_chunk,
                    )

                    if key in seen:
                        continue

                    matching_record = next(
                        (
                            record
                            for record in self.store.records
                            if record["document"] == document
                            and record["chunk"] == target_chunk
                        ),
                        None,
                    )

                    if matching_record is None:
                        continue

                    expanded_result = dict(
                        matching_record
                    )

                    expanded_result["score"] = result["score"]

                    if target_chunk == chunk_number:
                        expanded_result[
                            "retrieval_type"
                        ] = "semantic"
                    else:
                        expanded_result[
                            "retrieval_type"
                        ] = "neighbor"

                    expanded_results.append(
                        expanded_result
                    )

                    seen.add(key)

            return expanded_results