import random
from typing import Any

from app.config import get_settings
from app.utils.file_utils import write_csv, write_json


def build_sequences(
    events: list[dict[str, Any]],
    group_key: str,
    output_dir,
    event_product_actions: set[str] | None = None,
    split_by_group: bool = False,
) -> dict[str, list[dict[str, Any]]]:
    settings = get_settings()
    grouped: dict[str, list[dict[str, Any]]] = {}
    for event in events:
        if event_product_actions and event.get("action") not in event_product_actions:
            continue
        product_id = event.get("product_id")
        if not product_id:
            continue
        grouped.setdefault(event[group_key], []).append(event)

    grouped_sequences: dict[str, list[dict[str, Any]]] = {}
    for key, rows in grouped.items():
        rows.sort(key=lambda item: item["timestamp"])
        products = [row["product_id"] for row in rows]
        for idx in range(1, len(products)):
            start = max(0, idx - settings.max_sequence_len)
            grouped_sequences.setdefault(key, []).append(
                {
                    group_key: key,
                    "user_id": rows[idx].get("user_id"),
                    "input_sequence": products[start:idx],
                    "target_product": products[idx],
                    "target_timestamp": rows[idx]["timestamp"],
                }
            )
    if split_by_group:
        groups = list(grouped_sequences)
        random.shuffle(groups)
        n = len(groups)
        train_groups = set(groups[: int(n * 0.7)])
        val_groups = set(groups[int(n * 0.7) : int(n * 0.85)])
        test_groups = set(groups[int(n * 0.85) :])
        train = [row for key in train_groups for row in grouped_sequences[key]]
        val = [row for key in val_groups for row in grouped_sequences[key]]
        test = [row for key in test_groups for row in grouped_sequences[key]]
    else:
        train = []
        val = []
        test = []
        for rows in grouped_sequences.values():
            n = len(rows)
            if n < 3:
                train.extend(rows)
                continue
            train.extend(rows[: int(n * 0.7)])
            val.extend(rows[int(n * 0.7) : int(n * 0.85)])
            test.extend(rows[int(n * 0.85) :])
    random.shuffle(train)
    random.shuffle(val)
    random.shuffle(test)
    splits = {"train": train, "val": val, "test": test}
    for name, rows in splits.items():
        write_json(output_dir / f"{name}_sequences.json", rows)
        write_csv(output_dir / f"{name}_sequences.csv", rows)
    return splits
