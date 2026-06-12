from typing import Any

import requests

from app.config import get_settings


def generate_template_answer(intent: str, message: str, products: list[dict[str, Any]]) -> str:
    if intent == "greeting":
        return "Xin chào, tôi có thể tư vấn sản phẩm, so sánh sản phẩm hoặc gợi ý theo nhu cầu của bạn."
    if intent == "policy_question":
        return "Chính sách tham khảo: sản phẩm có thể được hỗ trợ đổi trả, bảo hành và giao hàng theo quy định của từng đơn hàng."
    if intent == "product_compare" and products:
        names = ", ".join(p["name"] for p in products[:3])
        return f"Tôi tìm thấy các sản phẩm có thể so sánh: {names}. Hãy ưu tiên rating, giá và thương hiệu phù hợp nhu cầu."
    if products:
        names = ", ".join(p["name"] for p in products[:3])
        return f"Dựa trên nhu cầu '{message}', bạn có thể tham khảo: {names}."
    return "Tôi chưa tìm thấy sản phẩm đủ phù hợp. Bạn có thể nói rõ hơn về ngân sách, thương hiệu hoặc danh mục mong muốn."


def generate_with_optional_llm(intent: str, message: str, products: list[dict[str, Any]]) -> str:
    settings = get_settings()
    fallback = generate_template_answer(intent, message, products)
    if not settings.openai_api_key and not settings.local_llm_url:
        return fallback
    try:
        if settings.local_llm_url:
            response = requests.post(settings.local_llm_url, json={"message": message, "products": products[:5]}, timeout=15)
            response.raise_for_status()
            return response.json().get("answer") or fallback
    except Exception:
        return fallback
    return fallback
