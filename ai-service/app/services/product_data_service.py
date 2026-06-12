from datetime import datetime, timezone
from typing import Any
import unicodedata

import requests

from app.config import get_settings
from app.services.path_service import PROCESSED_DIR, RAW_DIR, ensure_ai_dirs
from app.utils.file_utils import read_json, write_csv, write_json
from app.utils.scoring_utils import price_segment, rating_level
from app.utils.text_utils import slug_tokens

CATEGORIES = {"electronics", "book", "fashion"}


def fetch_and_save_products(limit: int = 200) -> list[dict[str, Any]]:
    ensure_ai_dirs()
    raw = _fetch_from_product_service(limit)
    if not raw:
        raise RuntimeError("No products returned from product-service. Seed product-service DB and ensure the service is running.")
    write_json(RAW_DIR / "products_raw.json", raw)
    products = [_normalize_product(item) for item in raw]
    write_json(PROCESSED_DIR / "products.json", products)
    write_csv(PROCESSED_DIR / "products.csv", products)
    return products


def load_products() -> list[dict[str, Any]]:
    products = read_json(PROCESSED_DIR / "products.json", [])
    return products or fetch_and_save_products()


def _fetch_from_product_service(limit: int) -> list[dict[str, Any]]:
    settings = get_settings()
    url = f"{settings.product_service_url.rstrip('/')}/api/products/internal/ai-products"
    try:
        response = requests.get(url, params={"limit": limit}, headers={"X-Internal-Api-Key": settings.internal_api_key}, timeout=10)
        response.raise_for_status()
        payload = response.json()
        return payload[:limit] if isinstance(payload, list) else []
    except Exception:
        return []


def _normalize_product(item: dict[str, Any]) -> dict[str, Any]:
    product_type = str(item.get("product_type") or "").lower()
    category = _normalize_category(item.get("category") or product_type, product_type)
    name = item.get("name") or "Unnamed product"
    price = float(item.get("price") or 0)
    rating = _synthetic_rating(name, category)
    brand = _brand(item, category)
    p_segment = price_segment(price)
    r_level = rating_level(rating)
    description = item.get("description") or f"{name} in {category}."
    detail = item.get("detail") or {}
    if isinstance(detail, dict):
        brand = detail.get("brand") or brand
    tags = slug_tokens(name, brand, category, description, p_segment, r_level)
    image = _image_url(item)
    service_id = item.get("id")
    return {
        "product_id": str(service_id),
        "external_id": f"product_service_{service_id}",
        "name": name,
        "brand": brand,
        "category": category,
        "price": price,
        "discount_percentage": _synthetic_discount(name, category),
        "rating": rating,
        "stock": int(item.get("stock") or 0),
        "description": description,
        "tags": tags[:16],
        "image_url": image,
        "thumbnail_url": image,
        "specifications": {
            "brand": brand,
            "category": category,
            "product_type": str(item.get("product_type") or category).upper(),
            "price_segment": p_segment,
            "rating_level": r_level,
            **_detail_specs(item),
        },
        "created_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
    }


def _normalize_category(value: str, product_type: str | None = None) -> str:
    text = str(value).lower()
    if text in {"electronics", "electronic", "book", "books", "fashion"}:
        return "book" if text == "books" else ("electronics" if text == "electronic" else text)

    normalized = _strip_accents(text)
    if any(token in normalized for token in ["tap chi", "truyen tranh", "tieu thuyet", "sach"]):
        return "book"
    if any(token in normalized for token in ["dien thoai", "may tinh", "ti vi", "tu lanh", "laptop", "pc"]):
        return "electronics"
    if any(token in normalized for token in ["ao", "quan", "vay", "thoi trang"]):
        return "fashion"

    product_type_map = {"book": "book", "electronics": "electronics", "fashion": "fashion"}
    return product_type_map.get(str(product_type or "").lower(), "electronics")


def _strip_accents(value: str) -> str:
    normalized = unicodedata.normalize("NFD", value)
    return "".join(char for char in normalized if unicodedata.category(char) != "Mn")


def _brand(item: dict[str, Any], category: str) -> str:
    if item.get("brand"):
        return item["brand"]
    detail = item.get("detail") if isinstance(item.get("detail"), dict) else {}
    if detail.get("brand"):
        return detail["brand"]
    if category == "book":
        return item.get("publisher") or detail.get("publisher") or "Publisher"
    if category == "fashion":
        return _infer_fashion_brand(item.get("name", ""))
    return "Generic"


def _detail_specs(item: dict[str, Any]) -> dict[str, Any]:
    specs = {}
    for key in ["warranty", "author", "publisher", "isbn", "size", "color"]:
        value = item.get(key)
        if value:
            specs[key] = value
    detail = item.get("detail")
    if isinstance(detail, dict):
        specs.update({k: v for k, v in detail.items() if v})
    return specs


def _image_url(item: dict[str, Any]) -> str:
    if item.get("image_url"):
        return item["image_url"]
    primary = item.get("primary_image") or {}
    if isinstance(primary, dict) and primary.get("image_url"):
        return primary["image_url"]
    images = item.get("images") or []
    if images and isinstance(images[0], dict):
        return images[0].get("image_url") or ""
    return "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=900&q=80"


def _synthetic_rating(name: str, category: str) -> float:
    base = 4.0 + (abs(hash(f"{name}:{category}:rating")) % 90) / 100
    return round(min(base, 4.9), 2)


def _synthetic_discount(name: str, category: str) -> float:
    return float(3 + abs(hash(f"{name}:{category}:discount")) % 23)


def _infer_fashion_brand(name: str) -> str:
    for brand in ["Levi's", "Nike", "Adidas", "Uniqlo", "Zara", "H&M", "Coach", "Ray-Ban", "Muji", "Mango", "Converse"]:
        if brand.lower().replace("'", "") in name.lower().replace("'", ""):
            return brand
    return "Fashion Brand"
