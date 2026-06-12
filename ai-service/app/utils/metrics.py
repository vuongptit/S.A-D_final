import math

import numpy as np


def ranking_metrics(topk: list[list[int]], targets: list[int], k: int = 5) -> dict[str, float]:
    if not targets:
        return {"precision@5": 0.0, "recall@5": 0.0, "hitrate@5": 0.0, "ndcg@5": 0.0}
    hits = []
    ndcgs = []
    for preds, target in zip(topk, targets, strict=False):
        window = preds[:k]
        hit = target in window
        hits.append(1.0 if hit else 0.0)
        if hit:
            rank = window.index(target) + 1
            ndcgs.append(1.0 / math.log2(rank + 1))
        else:
            ndcgs.append(0.0)
    hitrate = float(np.mean(hits))
    return {
        "precision@5": hitrate / k,
        "recall@5": hitrate,
        "hitrate@5": hitrate,
        "ndcg@5": float(np.mean(ndcgs)),
    }
