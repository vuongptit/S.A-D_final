import random
from datetime import datetime, timedelta, timezone
from typing import Any

from app.services.dataset_builder_service import build_sequences
from app.services.path_service import DATASET1_DIR, ensure_ai_dirs
from app.services.product_data_service import load_products
from app.services.user_data_service import load_users
from app.utils.file_utils import write_csv, write_json
from app.utils.scoring_utils import action_weight

ACTIONS = ["view", "click", "search", "add_to_cart", "remove_from_cart", "wishlist", "purchase", "rate"]


def generate_user_behavior_dataset(event_count: int = 150000) -> dict[str, Any]:
    ensure_ai_dirs()
    random.seed(42)
    users = load_users()
    products = load_products()
    by_category: dict[str, list[dict[str, Any]]] = {}
    by_brand: dict[str, list[dict[str, Any]]] = {}
    for product in products:
        by_category.setdefault(product["category"], []).append(product)
        by_brand.setdefault(product["brand"], []).append(product)
    user_favorites = {user["user_id"]: _favorite_products(user, products, by_category, by_brand) for user in users}
    events: list[dict[str, Any]] = []
    last_category: dict[str, str] = {}
    base_time = datetime.now(timezone.utc) - timedelta(days=90)
    event_no = 1
    per_user = max(1, event_count // max(1, len(users)))
    for user_idx, user in enumerate(users):
        favorites = user_favorites[user["user_id"]]
        position = random.randrange(len(favorites))
        session_no = 1
        local_idx = 0
        while local_idx < per_user and event_no <= event_count:
            journey = _build_product_journey(
                user,
                products,
                by_category,
                by_brand,
                last_category.get(user["user_id"]),
                favorites,
                position,
            )
            session_id = f"S{user_idx + 1:05d}{session_no:03d}"
            session_no += 1
            for step, (product, action) in enumerate(journey):
                if local_idx >= per_user or event_no > event_count:
                    break
                timestamp = base_time + timedelta(minutes=(user_idx * per_user + local_idx) * 3 + step)
                events.append(
                    {
                        "event_id": f"E{event_no:06d}",
                        "user_id": user["user_id"],
                        "session_id": session_id,
                        "product_id": product["product_id"],
                        "action": action,
                        "action_weight": action_weight(action),
                        "category": product["category"],
                        "brand": product["brand"],
                        "price": product["price"],
                        "timestamp": timestamp.replace(microsecond=0).isoformat(),
                        "metadata": {"source": "synthetic", "persona": user["shopping_persona"], "journey": "product_intent"},
                    }
                )
                event_no += 1
                local_idx += 1
                last_category[user["user_id"]] = product["category"]
            if favorites:
                position = (position + random.choices([0, 1, 2], weights=[70, 25, 5], k=1)[0]) % len(favorites)

    while event_no <= event_count:
        user = random.choice(users)
        favorites = user_favorites[user["user_id"]]
        journey = _build_product_journey(user, products, by_category, by_brand, None, favorites, 0)
        for product, action in journey:
            if event_no > event_count:
                break
            timestamp = base_time + timedelta(minutes=event_no * 3)
            events.append(
                {
                    "event_id": f"E{event_no:06d}",
                    "user_id": user["user_id"],
                    "session_id": f"S{random.randint(1, max(1000, event_count // 8)):06d}",
                    "product_id": product["product_id"],
                    "action": action,
                    "action_weight": action_weight(action),
                    "category": product["category"],
                    "brand": product["brand"],
                    "price": product["price"],
                    "timestamp": timestamp.replace(microsecond=0).isoformat(),
                    "metadata": {"source": "synthetic", "persona": user["shopping_persona"], "journey": "fill"},
                }
            )
            event_no += 1

    write_json(DATASET1_DIR / "events.json", events)
    write_csv(DATASET1_DIR / "events.csv", events)
    splits = build_sequences(events, "user_id", DATASET1_DIR)
    return {"events": len(events), "sequences": {key: len(value) for key, value in splits.items()}}


def _favorite_products(user, products, by_category, by_brand):
    pool = []
    for category in user.get("preferred_categories", []):
        pool.extend(by_category.get(category, []) * 5)
    for brand in user.get("preferred_brands", []):
        pool.extend(by_brand.get(brand, []) * 4)
    favorites = []
    while pool and len(favorites) < 8:
        product = random.choice(pool)
        if product not in favorites:
            favorites.append(product)
    return favorites or random.sample(products, k=min(len(products), 8))


def _build_product_journey(user, products, by_category, by_brand, last_category, favorites, position):
    anchor = _next_behavior_product(user, products, by_category, by_brand, last_category, favorites, position)
    related = _related_product(anchor, products, by_category, by_brand)
    alternative = _related_product(anchor, products, by_category, by_brand, exclude={anchor["product_id"], related["product_id"]})
    sensitivity = user.get("price_sensitivity")
    if sensitivity == "high" and anchor["price"] > 500:
        terminal = "remove_from_cart"
    else:
        terminal = random.choices(["purchase", "wishlist", "rate"], weights=[62, 24, 14], k=1)[0]
    templates = [
        [(anchor, "search"), (anchor, "view"), (anchor, "view"), (anchor, "click"), (anchor, "add_to_cart"), (anchor, terminal)],
        [(anchor, "view"), (anchor, "view"), (anchor, "click"), (anchor, "click"), (anchor, "add_to_cart"), (anchor, terminal)],
        [(anchor, "view"), (anchor, "click"), (anchor, "wishlist"), (anchor, "view"), (anchor, "add_to_cart"), (anchor, terminal)],
        [(related, "view"), (anchor, "view"), (anchor, "click"), (anchor, "add_to_cart"), (anchor, terminal)],
        [(anchor, "search"), (anchor, "view"), (alternative, "view"), (anchor, "click"), (anchor, terminal)],
    ]
    return random.choices(templates, weights=[48, 28, 14, 6, 4], k=1)[0]


def _related_product(anchor, products, by_category, by_brand, exclude=None):
    exclude = exclude or {anchor["product_id"]}
    pool = []
    pool.extend([p for p in by_brand.get(anchor["brand"], []) if p["product_id"] not in exclude] * 4)
    pool.extend([p for p in by_category.get(anchor["category"], []) if p["product_id"] not in exclude] * 3)
    candidates = pool or [p for p in products if p["product_id"] not in exclude]
    return random.choice(candidates or [anchor])


def _next_behavior_product(user, products, by_category, by_brand, last_category, favorites, position):
    if favorites and random.random() < 0.95:
        jitter = random.choices([0, 1, -1], weights=[82, 12, 6], k=1)[0]
        return favorites[(position + jitter) % len(favorites)]
    return _choose_product(user, products, by_category, by_brand, last_category, favorites)


def _choose_product(user, products, by_category, by_brand, last_category, favorites):
    if favorites and random.random() < 0.55:
        return random.choice(favorites)
    pool = []
    for category in user.get("preferred_categories", []):
        pool.extend(by_category.get(category, []) * 4)
    for brand in user.get("preferred_brands", []):
        pool.extend(by_brand.get(brand, []) * 3)
    if last_category and random.random() < 0.35:
        pool.extend(by_category.get(last_category, []) * 5)
    if user["shopping_persona"] == "budget_hunter":
        pool.extend([p for p in products if p["discount_percentage"] >= 10 or p["price"] < 100] * 3)
    if user["shopping_persona"] == "premium_buyer":
        pool.extend([p for p in products if p["rating"] >= 4.5 and p["price"] >= 300] * 3)
    if user["shopping_persona"] == "book_reader":
        pool.extend(by_category.get("book", []) * 5)
    if user["shopping_persona"] == "tech_enthusiast":
        pool.extend(by_category.get("electronics", []) * 5)
    if user["shopping_persona"] == "fashion_lover":
        pool.extend(by_category.get("fashion", []) * 5)
    return random.choice(pool or products)


def _choose_action(user, product, last_action: str = "view") -> str:
    weights = [34, 22, 8, 12, 4, 8, 8, 4]
    if last_action in {"view", "click"}:
        weights[ACTIONS.index("add_to_cart")] += 8
        weights[ACTIONS.index("purchase")] += 4
    if last_action == "add_to_cart":
        weights[ACTIONS.index("purchase")] += 14
        weights[ACTIONS.index("remove_from_cart")] += 4
    if user["price_sensitivity"] == "high" and product["price"] > 500:
        weights[ACTIONS.index("remove_from_cart")] += 8
        weights[ACTIONS.index("purchase")] -= 4
    if product["rating"] > 4.5:
        weights[ACTIONS.index("purchase")] += 3
        weights[ACTIONS.index("wishlist")] += 2
    return random.choices(ACTIONS, weights=weights, k=1)[0]
