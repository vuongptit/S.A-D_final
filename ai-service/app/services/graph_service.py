from collections import Counter
from typing import Any

from neo4j import GraphDatabase

from app.config import get_settings
from app.services.path_service import DATASET1_DIR, GRAPH_DIR, ensure_ai_dirs
from app.services.product_data_service import load_products
from app.services.user_data_service import load_users
from app.utils.file_utils import read_json, write_json


def build_graph() -> dict[str, Any]:
    ensure_ai_dirs()
    products = load_products()
    users = load_users()
    events = read_json(DATASET1_DIR / "events.json", [])
    similar = _similar_products(products)
    write_json(GRAPH_DIR / "similar_products.json", similar)
    try:
        driver = _driver()
        with driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
            for product in products:
                session.run(
                    """
                    MERGE (p:Product {product_id:$product_id})
                    SET p.name=$name, p.category=$category, p.brand=$brand, p.price=$price, p.rating=$rating
                    MERGE (c:Category {name:$category})
                    MERGE (b:Brand {name:$brand})
                    MERGE (p)-[:BELONGS_TO]->(c)
                    MERGE (p)-[:MADE_BY]->(b)
                    """,
                    **product,
                )
            for user in users:
                session.run("MERGE (u:User {user_id:$user_id}) SET u.persona=$persona", user_id=user["user_id"], persona=user["shopping_persona"])
            for event in events[:100000]:
                rel = {"view": "VIEWED", "click": "CLICKED", "add_to_cart": "ADDED_TO_CART", "purchase": "BOUGHT"}.get(event["action"])
                if rel:
                    session.run(
                        f"MATCH (u:User {{user_id:$user_id}}),(p:Product {{product_id:$product_id}}) MERGE (u)-[:{rel}]->(p)",
                        user_id=event["user_id"],
                        product_id=event["product_id"],
                    )
            for pid, rows in similar.items():
                for other in rows[:8]:
                    session.run(
                        "MATCH (p:Product {product_id:$pid}),(o:Product {product_id:$other}) MERGE (p)-[:SIMILAR_TO]->(o)",
                        pid=pid,
                        other=other,
                    )
        driver.close()
        return {"status": "ok", "products": len(products), "users": len(users), "events": len(events)}
    except Exception as exc:
        return {"status": "warning", "warning": f"Neo4j unavailable: {exc}", "fallback_file": str(GRAPH_DIR / "similar_products.json")}


def graph_recommendations(user_id: str, limit: int = 10) -> dict[str, Any]:
    products = {p["product_id"]: p for p in load_products()}
    try:
        driver = _driver()
        with driver.session() as session:
            result = session.run(
                """
                MATCH (:User {user_id:$user_id})-[]->(p:Product)-[:SIMILAR_TO]->(r:Product)
                WHERE NOT EXISTS { MATCH (:User {user_id:$user_id})-[:BOUGHT]->(r) }
                RETURN r.product_id AS product_id, count(*) AS score
                ORDER BY score DESC LIMIT $limit
                """,
                user_id=user_id,
                limit=limit,
            )
            rows = [(record["product_id"], float(record["score"])) for record in result]
        driver.close()
        warning = None
    except Exception as exc:
        rows = _fallback_graph_rows(user_id, limit)
        warning = f"Neo4j unavailable: {exc}"
    recs = []
    for pid, score in rows:
        product = products.get(pid)
        if product:
            recs.append({**product, "graph_score": score, "reason": "Similar to products from user behavior graph"})
    return {"user_id": user_id, "warning": warning, "recommendations": recs[:limit]}


def _fallback_graph_rows(user_id: str, limit: int) -> list[tuple[str, float]]:
    events = [e for e in read_json(DATASET1_DIR / "events.json", []) if e.get("user_id") == user_id]
    seen = [e["product_id"] for e in events if e.get("product_id")]
    similar = read_json(GRAPH_DIR / "similar_products.json", {})
    counter: Counter[str] = Counter()
    for pid in seen:
        counter.update(similar.get(pid, []))
    for pid in seen:
        counter.pop(pid, None)
    return [(pid, float(score)) for pid, score in counter.most_common(limit)]


def _similar_products(products: list[dict[str, Any]]) -> dict[str, list[str]]:
    result = {}
    for product in products:
        scored = []
        tags = set(product.get("tags", []))
        for other in products:
            if product["product_id"] == other["product_id"]:
                continue
            score = 0
            score += 3 if product["category"] == other["category"] else 0
            score += 2 if product["brand"] == other["brand"] else 0
            score += 1 if product["specifications"]["price_segment"] == other["specifications"]["price_segment"] else 0
            score += 1 if product["specifications"]["rating_level"] == other["specifications"]["rating_level"] else 0
            score += len(tags & set(other.get("tags", []))) * 0.2
            scored.append((score, other["product_id"]))
        scored.sort(reverse=True)
        result[product["product_id"]] = [pid for _, pid in scored[:12]]
    return result


def _driver():
    settings = get_settings()
    return GraphDatabase.driver(settings.neo4j_uri, auth=(settings.neo4j_username, settings.neo4j_password))
