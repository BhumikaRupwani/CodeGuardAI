from functools import lru_cache

import numpy as np

from ai_engine.rag.retriever import load_knowledge

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )


def generate_embeddings(texts):
    return get_model().encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False
    )


@lru_cache(maxsize=256)
def _cached_query_embedding(query):
    vector = generate_embeddings([query])[0]
    return tuple(float(value) for value in vector)


def clear_query_embedding_cache():
    _cached_query_embedding.cache_clear()


@lru_cache(maxsize=1)
def build_knowledge_index():
    entries = load_knowledge()

    documents = [
        " ".join([
            entry["title"],
            entry["description"],
            entry["impact"],
            entry["recommendation"],
            " ".join(entry["keywords"])
        ])
        for entry in entries
    ]

    vectors = generate_embeddings(documents)

    return entries, vectors


def semantic_search(query, top_k=3, min_score=0.35):
    if not query.strip() or top_k <= 0:
        return []

    entries, vectors = build_knowledge_index()

    query_vector = np.asarray(
        _cached_query_embedding(query.strip()),
        dtype=np.float32
    )

    scores = vectors @ query_vector

    ranked_indices = scores.argsort()[::-1]

    results = []

    for index in ranked_indices:
        score = float(scores[index])

        if score < min_score:
            continue

        results.append({
            **entries[index],
            "semantic_score": round(score, 4)
        })

        if len(results) >= top_k:
            break

    return results
