import torch
from sentence_transformers import SentenceTransformer

from app.config import EMBEDDING_MODEL_NAME


class Embedder:
    def __init__(self, model_name=EMBEDDING_MODEL_NAME):
        device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = SentenceTransformer(model_name, device=device)
        self.dimension = self.model.get_sentence_embedding_dimension()

    def embed_documents(self, texts):
        if not texts:
            return []
        vectors = self.model.encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=False,
            normalize_embeddings=False,
        )
        return vectors.astype("float32")

    def embed_query(self, text):
        vector = self.model.encode(
            [text],
            convert_to_numpy=True,
            show_progress_bar=False,
            normalize_embeddings=False,
        )
        return vector[0].astype("float32")
