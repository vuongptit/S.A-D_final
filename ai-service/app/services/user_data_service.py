import json
import random
from datetime import date, datetime, timezone
from typing import Any

import requests

from app.config import get_settings
from app.services.path_service import PROCESSED_DIR, ensure_ai_dirs
from app.utils.file_utils import read_json, write_csv, write_json

PERSONA_CATEGORIES = {
    "tech_enthusiast": ["electronics"],
    "book_reader": ["book"],
    "fashion_lover": ["fashion"],
    "budget_hunter": ["electronics", "book", "fashion"],
    "premium_buyer": ["electronics", "fashion"],
    "researcher": ["book", "electronics"],
    "gift_buyer": ["fashion", "book", "electronics"],
}


def generate_and_save_users(count: int = 1000) -> list[dict[str, Any]]:
    ensure_ai_dirs()
    users = _fetch_from_user_service(count)
    if not users:
        raise RuntimeError("No users returned from user-service. Seed user-service DB and ensure the service is running.")
    write_json(PROCESSED_DIR / "users.json", users)
    write_csv(PROCESSED_DIR / "users.csv", users)
    return users


def load_users() -> list[dict[str, Any]]:
    users = read_json(PROCESSED_DIR / "users.json", [])
    return users or generate_and_save_users()


def _fetch_from_user_service(limit: int) -> list[dict[str, Any]]:
    settings = get_settings()
    url = f"{settings.user_service_url.rstrip('/')}/api/users/internal/ai-users"
    try:
        response = requests.get(url, params={"limit": limit}, headers={"X-Internal-Api-Key": settings.internal_api_key}, timeout=10)
        response.raise_for_status()
        payload = response.json()
        rows = payload[:limit] if isinstance(payload, list) else []
        return [_normalize_user(row) for row in rows]
    except Exception:
        return []


def _normalize_user(row: dict[str, Any]) -> dict[str, Any]:
    metadata = _parse_profile_metadata(row.get("bio"))
    persona = metadata.get("shopping_persona") or random.choice(list(PERSONA_CATEGORIES))
    categories = metadata.get("preferred_categories") or PERSONA_CATEGORIES.get(persona, ["electronics"])
    brands = metadata.get("preferred_brands") or _default_brands(categories)
    return {
        "user_id": str(row["id"]),
        "full_name": row.get("full_name") or row.get("email"),
        "email": row.get("email"),
        "gender": str(row.get("gender") or "OTHER").lower(),
        "age": _age(row.get("date_of_birth")),
        "city": row.get("city") or row.get("province") or "Vietnam",
        "country": "Vietnam",
        "income_level": metadata.get("income_level", "middle"),
        "preferred_categories": [cat for cat in categories if cat in {"electronics", "book", "fashion"}],
        "preferred_brands": brands,
        "price_sensitivity": metadata.get("price_sensitivity", "medium"),
        "shopping_persona": persona,
        "created_at": row.get("created_at") or datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
    }


def _parse_profile_metadata(value: str | None) -> dict[str, Any]:
    if not value:
        return {}
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, dict) else {}
    except json.JSONDecodeError:
        return {}


def _age(date_value: str | None) -> int:
    if not date_value:
        return random.randint(18, 60)
    try:
        born = date.fromisoformat(date_value)
        today = date.today()
        return today.year - born.year - ((today.month, today.day) < (born.month, born.day))
    except ValueError:
        return random.randint(18, 60)


def _default_brands(categories: list[str]) -> list[str]:
    brands = {
        "electronics": ["Apple", "Samsung", "Sony", "Lenovo"],
        "book": ["O'Reilly Media", "Prentice Hall", "Avery"],
        "fashion": ["Nike", "Adidas", "Levi's", "Zara"],
    }
    pool = []
    for category in categories:
        pool.extend(brands.get(category, []))
    return random.sample(pool or ["Generic"], k=min(len(pool or ["Generic"]), 3))
