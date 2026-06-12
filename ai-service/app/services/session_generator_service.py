import random
from datetime import datetime, timedelta, timezone
from typing import Any

from app.services.dataset_builder_service import build_sequences
from app.services.path_service import DATASET2_DIR, ensure_ai_dirs
from app.services.product_data_service import load_products
from app.services.user_data_service import load_users
from app.utils.file_utils import write_csv, write_json

INTENTS = {
    "buy_electronics": ["electronics"],
    "buy_book": ["book"],
    "buy_fashion_item": ["fashion"],
    "compare_products": ["electronics", "book", "fashion"],
    "discount_hunting": ["electronics", "book", "fashion"],
    "gift_shopping": ["fashion", "book", "electronics"],
    "casual_browsing": ["electronics", "book", "fashion"],
}


def generate_session_shopping_dataset(session_count: int = 30000) -> dict[str, Any]:
    ensure_ai_dirs()
    random.seed(42)
    users = load_users()
    products = load_products()
    by_category: dict[str, list[dict[str, Any]]] = {}
    for product in products:
        by_category.setdefault(product["category"], []).append(product)
    sessions: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    base_time = datetime.now(timezone.utc) - timedelta(days=30)
    event_no = 1
    for idx in range(session_count):
        user = random.choice(users)
        intent = _intent_for_user(user)
        started = base_time + timedelta(minutes=idx * random.randint(2, 8))
        candidates = _intent_products(intent, products, user)
        viewed: list[dict[str, Any]] = []
        event_total = random.choices([2, 3, 4, 5, 6, 7, 8, 9], weights=[5, 12, 20, 24, 18, 12, 6, 3], k=1)[0]
        session_id = f"SS{idx + 1:06d}"
        abandoned = random.random() < 0.12
        anchor = random.choice(candidates)
        for step in range(event_total):
            action = _session_action(intent, step, event_total, abandoned)
            product = None
            query = None
            if action == "search":
                query = _query_for_intent(intent)
            else:
                product = _session_product(intent, candidates, products, by_category, viewed, step, anchor)
                viewed.append(product)
            events.append(
                {
                    "event_id": f"SE{event_no:06d}",
                    "session_id": session_id,
                    "user_id": user["user_id"],
                    "action": action,
                    "query": query,
                    "product_id": product["product_id"] if product else None,
                    "timestamp": (started + timedelta(minutes=step * random.randint(1, 4))).replace(microsecond=0).isoformat(),
                }
            )
            event_no += 1
        converting_events = [event for event in events if event["session_id"] == session_id and event["action"] in {"purchase", "add_to_cart"} and event["product_id"]]
        if converting_events and not abandoned:
            target_id = converting_events[-1]["product_id"]
        elif viewed:
            target_id = viewed[-1]["product_id"]
        else:
            target_id = random.choice(candidates)["product_id"]
        sessions.append(
            {
                "session_id": session_id,
                "user_id": user["user_id"],
                "intent": intent,
                "budget": random.choice(["low", "medium", "high"]),
                "started_at": started.replace(microsecond=0).isoformat(),
                "ended_at": (started + timedelta(minutes=event_total * 4)).replace(microsecond=0).isoformat(),
                "target_product": target_id,
                "abandoned": abandoned,
            }
        )
    write_json(DATASET2_DIR / "sessions.json", sessions)
    write_csv(DATASET2_DIR / "sessions.csv", sessions)
    write_json(DATASET2_DIR / "session_events.json", events)
    write_csv(DATASET2_DIR / "session_events.csv", events)
    splits = build_sequences(events, "session_id", DATASET2_DIR, {"view", "click", "compare", "add_to_cart", "purchase"}, split_by_group=True)
    return {"sessions": len(sessions), "events": len(events), "sequences": {key: len(value) for key, value in splits.items()}}


def _intent_for_user(user: dict[str, Any]) -> str:
    persona = user.get("shopping_persona")
    preferred = user.get("preferred_categories") or []
    if persona == "tech_enthusiast":
        return random.choices(["buy_electronics", "compare_products", "discount_hunting"], [60, 30, 10], k=1)[0]
    if persona == "book_reader":
        return random.choices(["buy_book", "gift_shopping", "casual_browsing"], [70, 15, 15], k=1)[0]
    if persona == "fashion_lover":
        return random.choices(["buy_fashion_item", "gift_shopping", "casual_browsing"], [65, 20, 15], k=1)[0]
    if persona == "budget_hunter":
        return random.choices(["discount_hunting", "compare_products", "casual_browsing"], [55, 30, 15], k=1)[0]
    if "book" in preferred and random.random() < 0.35:
        return "buy_book"
    return random.choice(list(INTENTS))


def _intent_products(intent: str, products: list[dict[str, Any]], user: dict[str, Any]) -> list[dict[str, Any]]:
    categories = INTENTS[intent]
    pool = [p for p in products if p["category"] in categories]
    if intent == "discount_hunting":
        pool = sorted(products, key=lambda p: p["discount_percentage"], reverse=True)[: max(10, len(products) // 3)]
    preferred_brands = set(user.get("preferred_brands") or [])
    if preferred_brands and random.random() < 0.65:
        preferred = [p for p in pool if p.get("brand") in preferred_brands]
        if preferred:
            pool = preferred + pool
    return pool or products


def _session_action(intent: str, step: int, total: int, abandoned: bool) -> str:
    if step == 0:
        return "search"
    if intent == "compare_products" and step in (2, 3):
        return random.choices(["compare", "view", "click"], [35, 45, 20], k=1)[0]
    if step == total - 1:
        if abandoned:
            return random.choices(["view", "click", "compare"], [55, 30, 15], k=1)[0]
        return random.choices(["purchase", "add_to_cart", "view"], [46, 42, 12], k=1)[0]
    if step == 1:
        return "view"
    if step == 2:
        return random.choices(["view", "click"], [35, 65], k=1)[0]
    return random.choices(["view", "click", "compare", "add_to_cart"], [36, 34, 8, 22], k=1)[0]


def _session_product(intent, candidates, products, by_category, viewed, step, anchor):
    if random.random() < 0.84:
        return anchor
    if viewed and random.random() < 0.55:
        return random.choice(viewed[-2:])
    if step > 2 and random.random() < 0.04:
        return random.choice(products)
    if random.random() < 0.55:
        same_category = by_category.get(anchor["category"], [])
        alternatives = [p for p in same_category if p["product_id"] != anchor["product_id"]]
        if alternatives:
            return random.choice(alternatives)
    if intent == "discount_hunting" and random.random() < 0.75:
        return random.choice(candidates[: max(3, len(candidates) // 2)])
    return random.choice(candidates)


def _query_for_intent(intent: str) -> str:
    return {
        "buy_electronics": "thiết bị điện tử tốt",
        "buy_book": "sách hay nên đọc",
        "buy_fashion_item": "thời trang đẹp",
        "compare_products": "so sánh sản phẩm",
        "discount_hunting": "sản phẩm giảm giá",
        "gift_shopping": "quà tặng",
        "casual_browsing": "sản phẩm phổ biến",
    }[intent]
