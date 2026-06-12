from typing import Any

from app.services.graph_service import graph_recommendations
from app.services.llm_service import generate_with_optional_llm
from app.services.recommendation_service import recommend_products
from app.services.vector_service import search_products_by_text


def chat(user_id: str | None, message: str) -> dict[str, Any]:
    intent = classify_intent(message)
    products: list[dict[str, Any]] = []
    sources: list[dict[str, str]] = []
    if intent == "greeting" or intent == "policy_question":
        answer = generate_with_optional_llm(intent, message, [])
        return {"answer": answer, "intent": intent, "products": [], "sources": []}
    if intent == "recommendation":
        recs = recommend_products(user_id=user_id, model="rnn", dataset="auto", limit=5)["recommendations"]
        products = recs
        sources.extend({"type": "recommendation", "product_id": p["product_id"]} for p in recs)
    else:
        faiss_hits = search_products_by_text(message, 5)
        products.extend(faiss_hits)
        sources.extend({"type": "faiss", "product_id": p["product_id"]} for p in faiss_hits)
        if user_id:
            graph_hits = graph_recommendations(user_id, 5)["recommendations"]
            existing = {p["product_id"] for p in products}
            products.extend([p for p in graph_hits if p["product_id"] not in existing])
            sources.extend({"type": "neo4j", "product_id": p["product_id"]} for p in graph_hits)
    answer = generate_with_optional_llm(intent, message, products)
    return {"answer": answer, "intent": intent, "products": products[:5], "sources": sources[:10]}


def classify_intent(message: str) -> str:
    text = message.lower()
    if any(word in text for word in ["hello", "hi", "xin chào", "chào"]):
        return "greeting"
    if any(word in text for word in ["so sánh", "khác nhau", "compare"]):
        return "product_compare"
    if any(word in text for word in ["đề xuất cho tôi", "phù hợp với tôi", "recommend"]):
        return "recommendation"
    if any(word in text for word in ["đổi trả", "bảo hành", "giao hàng", "thanh toán"]):
        return "policy_question"
    if any(word in text for word in ["nên mua", "tư vấn", "cần", "gợi ý", "recommend"]):
        return "product_advice"
    return "unknown"
