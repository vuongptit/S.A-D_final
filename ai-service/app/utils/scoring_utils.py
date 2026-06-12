def price_segment(price: float) -> str:
    if price < 100:
        return "budget"
    if price < 500:
        return "mid_range"
    if price < 1200:
        return "premium"
    return "luxury"


def rating_level(rating: float) -> str:
    if rating < 3:
        return "low"
    if rating < 4:
        return "medium"
    if rating < 4.7:
        return "high"
    return "excellent"


def action_weight(action: str) -> int:
    return {
        "view": 1,
        "click": 1,
        "search": 1,
        "add_to_cart": 3,
        "remove_from_cart": 2,
        "wishlist": 4,
        "purchase": 5,
        "rate": 5,
    }.get(action, 1)
