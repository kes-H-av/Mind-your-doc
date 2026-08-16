from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "Employees receive 24 days of annual leave.",
    "How many vacation days does an employee get?",
    "The capital of France is Paris."
]

embeddings = model.encode(sentences)

similarity = cosine_similarity(embeddings)

for i in range(len(sentences)):
    for j in range(i + 1, len(sentences)):
        print(
            f"\nSimilarity:\n"
            f'"{sentences[i]}"\n'
            f'"{sentences[j]}"\n'
            f"Score: {similarity[i][j]:.4f}"
        )