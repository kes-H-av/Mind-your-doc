import json
from pathlib import Path

import faiss
import numpy as np


class VectorStore:
    def __init__(self, dimension):
        self.dimension = int(dimension)
        self.index = faiss.IndexFlatIP(self.dimension)
        self.records = []
        self.vectors = np.empty((0, self.dimension), dtype="float32")

    @property
    def size(self):
        return len(self.records)

    def _validate(self, embeddings, records):
        vectors = np.asarray(embeddings, dtype="float32")
        if vectors.ndim != 2 or vectors.shape[1] != self.dimension:
            raise ValueError(
                f"Expected embeddings with shape (n, {self.dimension}); got {vectors.shape}"
            )
        if len(vectors) != len(records):
            raise ValueError("The number of embeddings must match the number of records")
        if not np.isfinite(vectors).all():
            raise ValueError("Embeddings contain non-finite values")
        return vectors.copy()

    def _rebuild_index(self):
        self.index = faiss.IndexFlatIP(self.dimension)
        if len(self.vectors):
            self.index.add(self.vectors)

    def add(self, embeddings, records):
        vectors = self._validate(embeddings, records)
        if not len(vectors):
            return
        faiss.normalize_L2(vectors)
        self.vectors = np.vstack([self.vectors, vectors])
        self.records.extend(records)
        self._rebuild_index()

    def replace_document(self, document_name, embeddings, records):
        vectors = self._validate(embeddings, records)
        keep = np.array(
            [record.get("document") != document_name for record in self.records],
            dtype=bool,
        )
        kept_vectors = self.vectors[keep]
        kept_records = [record for record, should_keep in zip(self.records, keep) if should_keep]

        if len(vectors):
            faiss.normalize_L2(vectors)
            self.vectors = np.vstack([kept_vectors, vectors])
        else:
            self.vectors = kept_vectors

        self.records = kept_records + records
        self._rebuild_index()

    def remove_document(self, document_name):
        keep = np.array(
            [record.get("document") != document_name for record in self.records],
            dtype=bool,
        )
        removed = len(self.records) - int(keep.sum())
        self.vectors = self.vectors[keep]
        self.records = [record for record, should_keep in zip(self.records, keep) if should_keep]
        self._rebuild_index()
        return removed

    def search(self, query_embedding, top_k=4):
        if not self.size:
            return []

        query = np.asarray(query_embedding, dtype="float32").reshape(1, -1)
        if query.shape[1] != self.dimension:
            raise ValueError(
                f"Expected query dimension {self.dimension}; got {query.shape[1]}"
            )
        if not np.isfinite(query).all():
            raise ValueError("Query embedding contains non-finite values")

        faiss.normalize_L2(query)
        result_count = min(max(1, int(top_k)), self.size)
        scores, indices = self.index.search(query, result_count)

        results = []
        for score, index in zip(scores[0], indices[0]):
            if index < 0:
                continue
            results.append({
                **self.records[int(index)],
                "score": float(score),
            })
        return results

    def save(self, directory):
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)

        faiss.write_index(self.index, str(directory / "vectors.faiss"))
        np.save(directory / "vectors.npy", self.vectors)

        with (directory / "chunks.json").open("w", encoding="utf-8") as file:
            json.dump(self.records, file, ensure_ascii=False, indent=2)

    @classmethod
    def load(cls, directory, dimension):
        directory = Path(directory)
        index_path = directory / "vectors.faiss"
        vectors_path = directory / "vectors.npy"
        records_path = directory / "chunks.json"

        if not (index_path.exists() and vectors_path.exists() and records_path.exists()):
            return cls(dimension)

        store = cls(dimension)
        store.index = faiss.read_index(str(index_path))
        store.vectors = np.load(vectors_path).astype("float32")

        with records_path.open("r", encoding="utf-8") as file:
            store.records = json.load(file)

        if store.index.d != store.dimension:
            raise ValueError("Saved FAISS index dimension does not match the configured model")
        if store.index.ntotal != len(store.records) or len(store.vectors) != len(store.records):
            raise ValueError("Saved FAISS index, vectors and chunk metadata are out of sync")

        return store
