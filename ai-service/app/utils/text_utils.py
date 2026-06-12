import re
from typing import Any

TOKEN_RE = re.compile(r"[a-zA-Z0-9]+")


def slug_tokens(*values: Any) -> list[str]:
    seen: set[str] = set()
    tokens: list[str] = []
    for value in values:
        text = " ".join(value) if isinstance(value, list) else str(value or "")
        for token in TOKEN_RE.findall(text.lower()):
            if len(token) > 1 and token not in seen:
                seen.add(token)
                tokens.append(token)
    return tokens


def normalize_score_map(scores: dict[str, float]) -> dict[str, float]:
    if not scores:
        return {}
    values = list(scores.values())
    lo, hi = min(values), max(values)
    if hi == lo:
        return {key: 1.0 for key in scores}
    return {key: (value - lo) / (hi - lo) for key, value in scores.items()}
