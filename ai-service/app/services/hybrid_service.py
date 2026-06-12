from typing import Any

from app.config import get_settings
from app.services.graph_service import graph_recommendations
from app.services.product_data_service import load_products
from app.services.recommendation_service import recommend_products
from app.services.training_service import resolve_dataset_name
from app.services.vector_service import search_products_by_text
from app.utils.text_utils import normalize_score_map, slug_tokens


def hybrid_recommendations(
    user_id: str,
    query: str | None = None,
    model: str = "rnn",
    dataset: str | None = "auto",
    limit: int = 10,
    current_product_id: str | None = None,
) -> dict[str, Any]:
    settings = get_settings()
    dataset = resolve_dataset_name(dataset, model)
    product_mode = bool(current_product_id or query)

    model_rows = recommend_products(user_id=user_id, model=model, dataset=dataset, limit=limit * 2)["recommendations"]
    graph_rows = graph_recommendations(user_id, limit * 2)["recommendations"]
    rag_rows = search_products_by_text(query, limit * 6) if query else []
    context_rows = _product_context_rows(current_product_id=current_product_id, query=query, limit=limit * 6)

    model_scores = normalize_score_map({row["product_id"]: row.get("score", 0.0) for row in model_rows})
    graph_scores = normalize_score_map({row["product_id"]: row.get("graph_score", 0.0) for row in graph_rows})
    rag_scores = normalize_score_map({row["product_id"]: row.get("similarity_score", 0.0) for row in rag_rows})
    context_scores = normalize_score_map({row["product_id"]: row.get("context_score", 0.0) for row in context_rows})
    weights = _weights(settings, product_mode=product_mode)

    merged: dict[str, dict[str, Any]] = {}
    for row in model_rows + graph_rows + rag_rows + context_rows:
        merged.setdefault(row["product_id"], dict(row)).update(row)

    results = []
    for pid, row in merged.items():
        if current_product_id and str(pid) == str(current_product_id):
            continue
        ms = model_scores.get(pid, 0.0)
        gs = graph_scores.get(pid, 0.0)
        rs = rag_scores.get(pid, 0.0)
        cs = context_scores.get(pid, 0.0)
        final = weights["model"] * ms + weights["graph"] * gs + weights["rag"] * rs + weights["context"] * cs
        results.append(
            {
                **row,
                "model_score": round(ms, 4),
                "graph_score": round(gs, 4),
                "rag_score": round(rs, 4),
                "context_score": round(cs, 4),
                "final_score": round(final, 4),
                "reason": _reason(product_mode),
            }
        )

    results.sort(key=lambda row: row["final_score"], reverse=True)
    return {
        "user_id": user_id,
        "query": query,
        "current_product_id": current_product_id,
        "dataset": dataset,
        "model": model,
        "weights": weights,
        "recommendations": results[:limit],
    }


def _weights(settings, product_mode: bool) -> dict[str, float]:
    if product_mode:
        return {"model": 0.15, "graph": 0.10, "rag": 0.35, "context": 0.40}
    return {
        "model": settings.hybrid_w_lstm,
        "graph": settings.hybrid_w_graph,
        "rag": settings.hybrid_w_rag,
        "context": 0.0,
    }


def _product_context_rows(current_product_id: str | None, query: str | None, limit: int) -> list[dict[str, Any]]:
    if not current_product_id and not query:
        return []

    products = load_products()
    product_map = {str(product["product_id"]): product for product in products}
    current = product_map.get(str(current_product_id)) if current_product_id else None
    current_tags = set(current.get("tags", [])) if current else set()
    current_specs = current.get("specifications", {}) if current else {}
    query_tokens = set(slug_tokens(query or ""))
    scored = []

    for product in products:
        if current_product_id and str(product["product_id"]) == str(current_product_id):
            continue

        specs = product.get("specifications", {})
        tags = set(product.get("tags", []))
        score = 0.0

        if current:
            score += 4.0 if product.get("category") == current.get("category") else 0.0
            score += 2.0 if product.get("brand") == current.get("brand") else 0.0
            score += 1.0 if specs.get("product_type") == current_specs.get("product_type") else 0.0
            score += 0.8 if specs.get("price_segment") == current_specs.get("price_segment") else 0.0
            score += min(len(tags & current_tags) * 0.25, 1.5)

        if query_tokens:
            score += min(len(query_tokens & tags) * 0.5, 2.0)

        score += float(product.get("rating", 0) or 0) / 10.0
        if score <= 0:
            continue

        row = dict(product)
        row["context_score"] = round(score, 4)
        scored.append(row)

    scored.sort(key=lambda row: (row["context_score"], row.get("rating", 0), row.get("stock", 0)), reverse=True)
    return scored[:limit]


def _reason(product_mode: bool) -> str:
    if product_mode:
        return "Liên quan trực tiếp đến sản phẩm đang xem và phù hợp với lịch sử mua sắm."
    return "Phù hợp với lịch sử hành vi, quan hệ sản phẩm và truy vấn hiện tại."
