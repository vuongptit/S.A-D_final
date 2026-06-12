from typing import Any

import numpy as np

from app.config import get_settings
from app.services.path_service import FAISS_DIR, ensure_ai_dirs
from app.services.product_data_service import load_products
from app.utils.file_utils import read_json, write_json


def build_faiss_index(force: bool = False) -> dict[str, Any]:
    ensure_ai_dirs()
    index_path = FAISS_DIR / "products.index"
    if index_path.exists() and not force:
        return {"status": "exists", "index": str(index_path)}
    products = load_products()
    docs = [_document(product) for product in products]
    try:
        import faiss

        model = _load_local_sentence_transformer()
        embeddings = model.encode(docs, normalize_embeddings=True).astype("float32")
        index = faiss.IndexFlatIP(embeddings.shape[1])
        index.add(embeddings)
        faiss.write_index(index, str(index_path))
        mode = "faiss"
    except Exception as exc:
        embeddings = np.array([_hash_embedding(doc) for doc in docs], dtype="float32")
        np.save(FAISS_DIR / "products_fallback.npy", embeddings)
        mode = f"fallback:{exc.__class__.__name__}"
    write_json(FAISS_DIR / "product_documents.json", docs)
    write_json(FAISS_DIR / "product_metadata.json", products)
    return {"status": "ok", "products": len(products), "mode": mode}


def search_products_by_text(query: str, top_k: int = 10) -> list[dict[str, Any]]:
    products = read_json(FAISS_DIR / "product_metadata.json", []) or load_products()
    docs = read_json(FAISS_DIR / "product_documents.json", [])
    if not docs:
        build_faiss_index()
        docs = read_json(FAISS_DIR / "product_documents.json", [])
        products = read_json(FAISS_DIR / "product_metadata.json", products)
    try:
        import faiss

        index_path = FAISS_DIR / "products.index"
        if not index_path.exists():
            raise FileNotFoundError("faiss index not built")
        model = _load_local_sentence_transformer()
        query_embedding = model.encode([query], normalize_embeddings=True).astype("float32")
        scores, indices = faiss.read_index(str(index_path)).search(query_embedding, top_k)
        return [_hit(products[i], float(scores[0][pos]), docs[i]) for pos, i in enumerate(indices[0]) if 0 <= i < len(products)]
    except Exception:
        query_tokens = set(query.lower().split())
        scored = []
        for idx, doc in enumerate(docs):
            doc_tokens = set(doc.lower().split())
            score = len(query_tokens & doc_tokens) / max(1, len(query_tokens))
            scored.append((score, idx))
        scored.sort(reverse=True)
        return [_hit(products[idx], float(score), docs[idx]) for score, idx in scored[:top_k]]


def _document(product: dict[str, Any]) -> str:
    specs = ", ".join(f"{k}: {v}" for k, v in product.get("specifications", {}).items())
    return (
        f"Product ID: {product['product_id']}\nName: {product['name']}\nBrand: {product['brand']}\n"
        f"Category: {product['category']}\nPrice: {product['price']}\nRating: {product['rating']}\n"
        f"Description: {product['description']}\nTags: {', '.join(product.get('tags', []))}\nSpecifications: {specs}"
    )


def _hash_embedding(text: str, dim: int = 384) -> list[float]:
    vec = np.zeros(dim, dtype="float32")
    for token in text.lower().split():
        vec[hash(token) % dim] += 1
    norm = np.linalg.norm(vec) or 1
    return (vec / norm).tolist()


def _load_local_sentence_transformer():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(get_settings().embedding_model, local_files_only=True)


def _hit(product: dict[str, Any], score: float, matched_text: str) -> dict[str, Any]:
    row = dict(product)
    row["similarity_score"] = round(score, 4)
    row["matched_text"] = matched_text
    return row
