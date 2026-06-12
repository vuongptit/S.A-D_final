import argparse
import csv
import hashlib
import json
import random
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
MODEL_DATASETS = {
    "lstm": DATA_DIR / "dataset_lstm_user_behavior",
    "bilstm": DATA_DIR / "dataset_bilstm_user_behavior",
    "rnn": DATA_DIR / "dataset_rnn_user_behavior",
}
LEGACY_USER_BEHAVIOR_DIR = DATA_DIR / "dataset_1_user_behavior"
MAX_SEQUENCE_LEN = 10
ACTION_WEIGHTS = {
    "view": 1.0,
    "click": 1.5,
    "search": 1.2,
    "add_to_cart": 3.0,
    "remove_from_cart": -1.0,
    "wishlist": 2.0,
    "purchase": 5.0,
    "rate": 2.5,
}
PERSONA_CATEGORIES = {
    "tech_enthusiast": ["electronics"],
    "book_reader": ["book"],
    "fashion_lover": ["fashion"],
    "budget_hunter": ["electronics", "book", "fashion"],
    "premium_buyer": ["electronics", "fashion"],
    "researcher": ["book", "electronics"],
    "gift_buyer": ["fashion", "book", "electronics"],
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate model-specific user behavior datasets from current web data.")
    parser.add_argument("--gateway", default="http://localhost")
    parser.add_argument("--internal-key", default="dev-internal-key")
    parser.add_argument("--event-count", type=int, default=5000)
    args = parser.parse_args()

    raw_products = fetch_json(f"{args.gateway.rstrip('/')}/api/products/internal/ai-products", args.internal_key)
    raw_users = fetch_json(f"{args.gateway.rstrip('/')}/api/users/internal/ai-users", args.internal_key)
    if not raw_products:
        raise RuntimeError("Product API returned no products.")
    if not raw_users:
        raise RuntimeError("User API returned no customers.")

    products = [normalize_product(row) for row in raw_products]
    users = [normalize_user(row, index) for index, row in enumerate(raw_users)]

    write_json(RAW_DIR / "products_raw.json", raw_products)
    write_json(PROCESSED_DIR / "products.json", products)
    write_csv(PROCESSED_DIR / "products.csv", products)
    write_json(PROCESSED_DIR / "users.json", users)
    write_csv(PROCESSED_DIR / "users.csv", users)

    summaries = {}
    for model, output_dir in MODEL_DATASETS.items():
        seed = {"lstm": 1401, "bilstm": 2402, "rnn": 3403}[model]
        events = generate_events(model, users, products, args.event_count, seed)
        write_dataset(output_dir, events)
        summaries[model] = summarize_dataset(output_dir, events)

    copy_dataset(MODEL_DATASETS["bilstm"], LEGACY_USER_BEHAVIOR_DIR)

    print(json.dumps({"products": len(products), "users": len(users), "datasets": summaries}, ensure_ascii=False, indent=2))


def fetch_json(url: str, internal_key: str) -> list[dict[str, Any]]:
    request = Request(url, headers={"X-Internal-Api-Key": internal_key})
    with urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return payload if isinstance(payload, list) else []


def normalize_product(row: dict[str, Any]) -> dict[str, Any]:
    product_type = str(row.get("product_type") or "").lower()
    category = normalize_category(row.get("category") or product_type, product_type)
    name = row.get("name") or f"Product {row.get('id')}"
    price = float(row.get("price") or 0)
    brand = infer_brand(row, category)
    rating = stable_float(f"{name}:rating", 4.0, 4.9)
    discount = round(stable_float(f"{name}:discount", 3.0, 25.0), 2)
    image_url = row.get("image_url") or ""
    detail = row.get("detail") if isinstance(row.get("detail"), dict) else {}
    return {
        "product_id": str(row.get("id")),
        "external_id": f"product_service_{row.get('id')}",
        "name": name,
        "brand": brand,
        "category": category,
        "price": price,
        "discount_percentage": discount,
        "rating": rating,
        "stock": int(row.get("stock") or 0),
        "description": row.get("description") or "",
        "tags": slug_tokens(name, brand, category, row.get("description") or ""),
        "image_url": image_url,
        "thumbnail_url": image_url,
        "specifications": {
            "brand": brand,
            "category": category,
            "product_type": str(row.get("product_type") or category).upper(),
            "price_segment": price_segment(price),
            "rating_level": rating_level(rating),
            **{key: value for key, value in detail.items() if value},
        },
        "created_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
    }


def normalize_user(row: dict[str, Any], index: int) -> dict[str, Any]:
    metadata = parse_json_dict(row.get("bio"))
    personas = list(PERSONA_CATEGORIES)
    persona = metadata.get("shopping_persona") or personas[index % len(personas)]
    categories = metadata.get("preferred_categories") or PERSONA_CATEGORIES.get(persona, ["electronics"])
    return {
        "user_id": str(row.get("id")),
        "full_name": row.get("full_name") or row.get("email"),
        "email": row.get("email"),
        "gender": str(row.get("gender") or "OTHER").lower(),
        "age": 18 + index % 35,
        "city": row.get("city") or "Vietnam",
        "country": "Vietnam",
        "income_level": metadata.get("income_level", "middle"),
        "preferred_categories": [cat for cat in categories if cat in {"electronics", "book", "fashion"}] or ["electronics"],
        "preferred_brands": metadata.get("preferred_brands") or default_brands(categories),
        "price_sensitivity": metadata.get("price_sensitivity", ["low", "medium", "high"][index % 3]),
        "shopping_persona": persona,
        "created_at": row.get("created_at") or datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
    }


def generate_events(model: str, users: list[dict[str, Any]], products: list[dict[str, Any]], event_count: int, seed: int) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    by_category = group_by(products, "category")
    by_brand = group_by(products, "brand")
    favorites = {user["user_id"]: favorite_products(user, products, by_category, by_brand, rng) for user in users}
    base_time = datetime.now(timezone.utc) - timedelta(days=60)
    events = []
    session_counter = {user["user_id"]: 1 for user in users}
    positions = {user["user_id"]: rng.randrange(max(1, len(favorites[user["user_id"]]))) for user in users}

    while len(events) < event_count:
        user = users[len(events) % len(users)]
        user_id = user["user_id"]
        journey = product_journey(model, user, products, by_category, by_brand, favorites[user_id], positions[user_id], rng)
        session_id = f"{model.upper()}-S{int(user_id):04d}-{session_counter[user_id]:04d}"
        session_counter[user_id] += 1
        positions[user_id] = (positions[user_id] + 1) % max(1, len(favorites[user_id]))
        for product, action in journey:
            if len(events) >= event_count:
                break
            timestamp = base_time + timedelta(minutes=len(events) * 2)
            events.append(
                {
                    "event_id": f"{model.upper()}-E{len(events) + 1:06d}",
                    "user_id": user_id,
                    "session_id": session_id,
                    "product_id": product["product_id"],
                    "action": action,
                    "action_weight": ACTION_WEIGHTS[action],
                    "category": product["category"],
                    "brand": product["brand"],
                    "price": product["price"],
                    "timestamp": timestamp.replace(microsecond=0).isoformat(),
                    "metadata": {"source": "web_catalog_synthetic", "model_dataset": model, "persona": user["shopping_persona"]},
                }
            )
    return events


def product_journey(model: str, user, products, by_category, by_brand, favorites, position, rng):
    anchor = favorites[position % len(favorites)] if favorites else rng.choice(products)
    related = related_product(anchor, products, by_category, by_brand, rng, {anchor["product_id"]})
    alternative = related_product(anchor, products, by_category, by_brand, rng, {anchor["product_id"], related["product_id"]})
    terminal = rng.choices(["purchase", "wishlist", "rate", "remove_from_cart"], weights=[58, 24, 12, 6], k=1)[0]
    if user["price_sensitivity"] == "high" and anchor["price"] > 5_000_000:
        terminal = rng.choices(["purchase", "wishlist", "remove_from_cart"], weights=[35, 38, 27], k=1)[0]
    templates = {
        "lstm": [
            [(anchor, "search"), (anchor, "view"), (anchor, "click"), (anchor, "add_to_cart"), (anchor, terminal)],
            [(related, "view"), (anchor, "view"), (anchor, "click"), (anchor, terminal)],
        ],
        "bilstm": [
            [(alternative, "view"), (related, "view"), (anchor, "view"), (anchor, "click"), (anchor, "add_to_cart"), (anchor, terminal)],
            [(anchor, "search"), (related, "view"), (anchor, "view"), (anchor, "wishlist"), (anchor, terminal)],
        ],
        "rnn": [
            [(anchor, "view"), (anchor, "click"), (anchor, "add_to_cart"), (anchor, terminal)],
            [(anchor, "search"), (anchor, "view"), (related, "click"), (anchor, terminal)],
        ],
    }
    return rng.choice(templates[model])


def write_dataset(output_dir: Path, events: list[dict[str, Any]]) -> None:
    write_json(output_dir / "events.json", events)
    write_csv(output_dir / "events.csv", events)
    splits = build_sequences(events)
    for name, rows in splits.items():
        write_json(output_dir / f"{name}_sequences.json", rows)
        write_csv(output_dir / f"{name}_sequences.csv", rows)


def build_sequences(events: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for event in events:
        grouped.setdefault(event["user_id"], []).append(event)
    train, val, test = [], [], []
    for user_id, rows in grouped.items():
        rows.sort(key=lambda item: item["timestamp"])
        products = [row["product_id"] for row in rows]
        sequences = []
        for index in range(1, len(products)):
            start = max(0, index - MAX_SEQUENCE_LEN)
            sequences.append(
                {
                    "user_id": user_id,
                    "input_sequence": products[start:index],
                    "target_product": products[index],
                    "target_timestamp": rows[index]["timestamp"],
                }
            )
        n = len(sequences)
        train.extend(sequences[: int(n * 0.7)])
        val.extend(sequences[int(n * 0.7) : int(n * 0.85)])
        test.extend(sequences[int(n * 0.85) :])
    random.Random(42).shuffle(train)
    random.Random(43).shuffle(val)
    random.Random(44).shuffle(test)
    return {"train": train, "val": val, "test": test}


def summarize_dataset(output_dir: Path, events: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "path": str(output_dir.relative_to(BASE_DIR)),
        "events": len(events),
        "train": len(read_json(output_dir / "train_sequences.json")),
        "val": len(read_json(output_dir / "val_sequences.json")),
        "test": len(read_json(output_dir / "test_sequences.json")),
    }


def copy_dataset(source: Path, target: Path) -> None:
    for filename in [
        "events.json",
        "events.csv",
        "train_sequences.json",
        "train_sequences.csv",
        "val_sequences.json",
        "val_sequences.csv",
        "test_sequences.json",
        "test_sequences.csv",
    ]:
        data = source.joinpath(filename).read_bytes()
        target.joinpath(filename).parent.mkdir(parents=True, exist_ok=True)
        target.joinpath(filename).write_bytes(data)


def favorite_products(user, products, by_category, by_brand, rng):
    pool = []
    for category in user.get("preferred_categories", []):
        pool.extend(by_category.get(category, []) * 5)
    for brand in user.get("preferred_brands", []):
        pool.extend(by_brand.get(brand, []) * 3)
    if not pool:
        pool = products
    picked = []
    while pool and len(picked) < min(12, len(products)):
        product = rng.choice(pool)
        if product not in picked:
            picked.append(product)
    return picked or products[:1]


def related_product(anchor, products, by_category, by_brand, rng, exclude):
    pool = [p for p in by_brand.get(anchor["brand"], []) if p["product_id"] not in exclude] * 3
    pool.extend([p for p in by_category.get(anchor["category"], []) if p["product_id"] not in exclude] * 2)
    pool = pool or [p for p in products if p["product_id"] not in exclude]
    return rng.choice(pool or [anchor])


def normalize_category(value: str, product_type: str) -> str:
    text = strip_accents(str(value).lower())
    if any(token in text for token in ["tap chi", "truyen tranh", "tieu thuyet", "sach"]):
        return "book"
    if any(token in text for token in ["dien thoai", "may tinh", "ti vi", "tu lanh", "laptop", "pc"]):
        return "electronics"
    if any(token in text for token in ["ao", "quan", "vay", "thoi trang"]):
        return "fashion"
    if product_type in {"book", "electronics", "fashion"}:
        return product_type
    return "electronics"


def infer_brand(row: dict[str, Any], category: str) -> str:
    detail = row.get("detail") if isinstance(row.get("detail"), dict) else {}
    if detail.get("brand"):
        return detail["brand"]
    if category == "book":
        return detail.get("publisher") or "NXB Tổng hợp"
    if category == "fashion":
        return "Fashion Brand"
    return row.get("brand") or "Generic"


def default_brands(categories: list[str]) -> list[str]:
    brands = {
        "electronics": ["Samsung", "Apple", "Lenovo", "LG"],
        "book": ["NXB Văn học", "NXB Kim Đồng", "NXB Thể thao"],
        "fashion": ["Fashion Brand", "Nike", "Adidas", "Uniqlo"],
    }
    pool = []
    for category in categories:
        pool.extend(brands.get(category, []))
    return pool[:3] or ["Generic"]


def group_by(rows: list[dict[str, Any]], key: str) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        result.setdefault(row[key], []).append(row)
    return result


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fieldnames = list(rows[0])
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: csv_value(row.get(key)) for key in fieldnames})


def csv_value(value: Any) -> Any:
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return value


def stable_float(key: str, low: float, high: float) -> float:
    digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
    ratio = int(digest[:8], 16) / 0xFFFFFFFF
    return round(low + (high - low) * ratio, 2)


def price_segment(price: float) -> str:
    if price < 100_000:
        return "budget"
    if price < 1_000_000:
        return "mid"
    if price < 10_000_000:
        return "premium"
    return "luxury"


def rating_level(rating: float) -> str:
    if rating >= 4.6:
        return "excellent"
    if rating >= 4.2:
        return "high"
    return "standard"


def strip_accents(value: str) -> str:
    normalized = unicodedata.normalize("NFD", value)
    return "".join(char for char in normalized if unicodedata.category(char) != "Mn")


def slug_tokens(*values: str) -> list[str]:
    text = strip_accents(" ".join(values).lower())
    tokens = ["".join(char for char in part if char.isalnum()) for part in text.split()]
    return [token for token in tokens if len(token) >= 2][:16]


def parse_json_dict(value: str | None) -> dict[str, Any]:
    if not value:
        return {}
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


if __name__ == "__main__":
    main()
