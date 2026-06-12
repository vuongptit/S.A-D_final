from collections import Counter
from typing import Any

import torch

from app.config import get_settings
from app.services.path_service import BILSTM_DATASET_DIR, DATASET1_DIR, DATASET2_DIR, LSTM_DATASET_DIR, RNN_DATASET_DIR
from app.services.product_data_service import load_products
from app.services.training_service import load_trained_model, resolve_dataset_name
from app.services.user_data_service import load_users
from app.utils.file_utils import read_json


def recommend_products(
    user_id: str | None = None,
    session_id: str | None = None,
    model: str = "lstm",
    dataset: str | None = "auto",
    limit: int | None = None,
) -> dict[str, Any]:
    settings = get_settings()
    limit = limit or settings.default_recommend_limit
    dataset = resolve_dataset_name(dataset, model)
    products = load_products()
    product_map = {p["product_id"]: p for p in products}
    history = _history(user_id, session_id, dataset)
    model_result = load_trained_model(dataset, model)
    if model_result and history:
        recs = _model_recommendations(model_result, history, product_map, limit, user_id)
        fallback = False
    else:
        recs = _rule_based(user_id, products, history, limit)
        fallback = True
    return {"user_id": user_id, "session_id": session_id, "dataset": dataset, "model": model, "fallback": fallback, "recommendations": recs}


def _model_recommendations(model_result, history: list[str], product_map: dict[str, dict[str, Any]], limit: int, user_id: str | None):
    model, checkpoint = model_result
    settings = get_settings()
    product2idx = checkpoint["product2idx"]
    idx2product = checkpoint["idx2product"]
    sequence = [product2idx.get(pid, 0) for pid in history][-settings.max_sequence_len :]
    padded = [0] * (settings.max_sequence_len - len(sequence)) + sequence
    context2idx = checkpoint.get("context2idx", {})
    context_id = context2idx.get(str(user_id or ""), 0)
    with torch.no_grad():
        probs = torch.softmax(model(torch.tensor([padded], dtype=torch.long), torch.tensor([context_id], dtype=torch.long)), dim=1)[0]
    seen = set(history)
    rows = []
    for idx in torch.topk(probs, k=min(len(product2idx), limit + len(seen) + 10)).indices.tolist():
        pid = idx2product.get(str(idx))
        if not pid or pid in seen or pid not in product_map:
            continue
        rows.append(_product_response(product_map[pid], float(probs[idx]), "Model sequence score from recent behavior"))
        if len(rows) >= limit:
            break
    return rows


def _rule_based(user_id: str | None, products: list[dict[str, Any]], history: list[str], limit: int):
    users = {user["user_id"]: user for user in load_users()}
    user = users.get(user_id or "")
    purchased_or_seen = set(history)
    candidates = [p for p in products if p["product_id"] not in purchased_or_seen]
    if user:
        preferred_categories = set(user.get("preferred_categories", []))
        preferred_brands = set(user.get("preferred_brands", []))
        candidates.sort(
            key=lambda p: (
                p["category"] in preferred_categories,
                p["brand"] in preferred_brands,
                p["rating"],
                p["discount_percentage"],
            ),
            reverse=True,
        )
    else:
        candidates.sort(key=lambda p: (p["rating"], p["stock"], p["discount_percentage"]), reverse=True)
    return [_product_response(product, 1.0 - idx * 0.01, "Fallback popular/preference recommendation") for idx, product in enumerate(candidates[:limit])]


def _history(user_id: str | None, session_id: str | None, dataset: str) -> list[str]:
    dataset_dir = _dataset_dir(dataset)
    if dataset == "session_shopping":
        rows = read_json(dataset_dir / "session_events.json", [])
        rows = [r for r in rows if (session_id and r.get("session_id") == session_id) or (user_id and r.get("user_id") == user_id)]
    else:
        rows = read_json(dataset_dir / "events.json", [])
        rows = [r for r in rows if user_id and r.get("user_id") == user_id]
    rows.sort(key=lambda r: r.get("timestamp", ""))
    return [r["product_id"] for r in rows if r.get("product_id")]


def popular_product_ids(limit: int = 50) -> list[str]:
    rows = read_json(DATASET1_DIR / "events.json", [])
    counter = Counter(row["product_id"] for row in rows if row.get("product_id"))
    return [pid for pid, _ in counter.most_common(limit)]


def _dataset_dir(dataset: str):
    if dataset == "lstm_user_behavior":
        return LSTM_DATASET_DIR
    if dataset == "bilstm_user_behavior":
        return BILSTM_DATASET_DIR
    if dataset == "rnn_user_behavior":
        return RNN_DATASET_DIR
    if dataset == "session_shopping":
        return DATASET2_DIR
    return DATASET1_DIR


def _product_response(product: dict[str, Any], score: float, reason: str) -> dict[str, Any]:
    return {
        "product_id": product["product_id"],
        "name": product["name"],
        "brand": product["brand"],
        "category": product["category"],
        "price": product["price"],
        "rating": product["rating"],
        "image_url": product["image_url"],
        "score": round(float(score), 4),
        "reason": reason,
    }
