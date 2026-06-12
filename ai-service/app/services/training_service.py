import copy
import json
from pathlib import Path
from typing import Any

import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset

from app.config import get_settings
from app.models.bilstm_model import BiLSTMRecommender
from app.models.lstm_model import LSTMRecommender
from app.models.rnn_model import RNNRecommender
from app.services.path_service import (
    BILSTM_DATASET_DIR,
    DATASET1_DIR,
    DATASET2_DIR,
    LSTM_DATASET_DIR,
    MAPPINGS_DIR,
    METRICS_DIR,
    MODELS_DIR,
    RNN_DATASET_DIR,
    ensure_ai_dirs,
)
from app.services.product_data_service import load_products
from app.utils.file_utils import read_json, write_json
from app.utils.metrics import ranking_metrics

MODEL_DATASETS = {
    "lstm": "lstm_user_behavior",
    "bilstm": "bilstm_user_behavior",
    "rnn": "rnn_user_behavior",
}


class SequenceDataset(Dataset):
    def __init__(self, rows: list[dict[str, Any]], product2idx: dict[str, int], context2idx: dict[str, int], max_len: int):
        self.rows = rows
        self.product2idx = product2idx
        self.context2idx = context2idx
        self.max_len = max_len

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, idx: int):
        row = self.rows[idx]
        sequence = [self.product2idx.get(pid, 0) for pid in row["input_sequence"]][-self.max_len :]
        padded = [0] * (self.max_len - len(sequence)) + sequence
        context = self.context2idx.get(str(row.get("user_id") or ""), 0)
        target = self.product2idx.get(row["target_product"], 0)
        return torch.tensor(padded, dtype=torch.long), torch.tensor(context, dtype=torch.long), torch.tensor(target, dtype=torch.long)


def train_model(dataset: str, model_name: str, epochs: int = 10, batch_size: int = 64, lr: float = 0.001) -> dict[str, Any]:
    ensure_ai_dirs()
    torch.manual_seed(42)
    settings = get_settings()
    dataset = resolve_dataset_name(dataset, model_name)
    dataset_dir = _dataset_dir(dataset)
    train_rows = read_json(dataset_dir / "train_sequences.json", [])
    val_rows = read_json(dataset_dir / "val_sequences.json", [])
    test_rows = read_json(dataset_dir / "test_sequences.json", [])
    if not train_rows:
        raise ValueError(f"No training sequences found for {dataset}. Generate dataset first.")
    product2idx, idx2product = build_product_mappings()
    context2idx, idx2context = build_context_mappings(train_rows + val_rows + test_rows)
    train_loader = DataLoader(SequenceDataset(train_rows, product2idx, context2idx, settings.max_sequence_len), batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(SequenceDataset(val_rows or test_rows, product2idx, context2idx, settings.max_sequence_len), batch_size=batch_size)
    test_loader = DataLoader(SequenceDataset(test_rows or val_rows, product2idx, context2idx, settings.max_sequence_len), batch_size=batch_size)
    model = _make_model(model_name, len(product2idx), len(context2idx))
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-5)
    criterion = nn.CrossEntropyLoss(ignore_index=0, label_smoothing=0.03)
    history = []
    best_score = -1.0
    best_state = copy.deepcopy(model.state_dict())
    best_metrics: dict[str, Any] = {}
    for epoch in range(epochs):
        model.train()
        losses = []
        correct = total = 0
        for x, context_ids, y in train_loader:
            optimizer.zero_grad()
            logits = model(x, context_ids)
            loss = criterion(logits, y)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            losses.append(float(loss.item()))
            pred = logits.argmax(dim=1)
            mask = y != 0
            correct += int((pred[mask] == y[mask]).sum().item())
            total += int(mask.sum().item())
        train_loss = sum(losses) / max(1, len(losses))
        train_accuracy = correct / max(1, total)
        val_metrics = evaluate_model(model, val_loader)
        score = val_metrics.get("ndcg@5", 0.0)
        history.append({"epoch": epoch + 1, "loss": train_loss, "accuracy": train_accuracy, **{f"val_{key}": value for key, value in val_metrics.items()}})
        if score > best_score:
            best_score = score
            best_state = copy.deepcopy(model.state_dict())
            best_metrics = dict(val_metrics)
            best_metrics["best_epoch"] = epoch + 1
    model.load_state_dict(best_state)
    metrics = best_metrics or evaluate_model(model, val_loader)
    test_metrics = evaluate_model(model, test_loader)
    best_epoch = int(metrics.get("best_epoch", epochs))
    train_row = history[best_epoch - 1] if history else {"loss": 0.0, "accuracy": 0.0}
    metrics.update(
        {
            "loss": train_row["loss"],
            "accuracy": metrics.get("accuracy", train_row["accuracy"]),
            "epochs": epochs,
            "best_epoch": best_epoch,
            "history": history,
            "test": test_metrics,
        }
    )
    torch.save(
        {
            "state_dict": model.state_dict(),
            "num_products": len(product2idx),
            "num_contexts": len(context2idx),
            "product2idx": product2idx,
            "idx2product": idx2product,
            "context2idx": context2idx,
            "idx2context": idx2context,
        },
        MODELS_DIR / f"{dataset}_{model_name}.pt",
    )
    metrics_path = METRICS_DIR / f"{dataset}_{model_name}_metrics.json"
    write_json(metrics_path, metrics)
    update_comparison(dataset, model_name, metrics)
    return metrics


def evaluate_model(model, loader) -> dict[str, float]:
    model.eval()
    correct = total = 0
    all_topk: list[list[int]] = []
    targets: list[int] = []
    with torch.no_grad():
        for x, context_ids, y in loader:
            logits = model(x, context_ids)
            pred = logits.argmax(dim=1)
            mask = y != 0
            correct += int((pred[mask] == y[mask]).sum().item())
            total += int(mask.sum().item())
            topk = torch.topk(logits, k=min(5, logits.shape[1]), dim=1).indices.tolist()
            all_topk.extend(topk)
            targets.extend(y.tolist())
    metrics = ranking_metrics(all_topk, targets)
    metrics["accuracy"] = correct / max(1, total)
    return metrics


def build_product_mappings() -> tuple[dict[str, int], dict[str, str]]:
    products = load_products()
    product2idx = {product["product_id"]: idx + 1 for idx, product in enumerate(products)}
    idx2product = {str(idx): pid for pid, idx in product2idx.items()}
    write_json(MAPPINGS_DIR / "product2idx.json", product2idx)
    write_json(MAPPINGS_DIR / "idx2product.json", idx2product)
    return product2idx, idx2product


def build_context_mappings(rows: list[dict[str, Any]]) -> tuple[dict[str, int], dict[str, str]]:
    contexts = sorted({str(row.get("user_id")) for row in rows if row.get("user_id")})
    context2idx = {context: idx + 1 for idx, context in enumerate(contexts)}
    idx2context = {str(idx): context for context, idx in context2idx.items()}
    write_json(MAPPINGS_DIR / "context2idx.json", context2idx)
    write_json(MAPPINGS_DIR / "idx2context.json", idx2context)
    return context2idx, idx2context


def update_comparison(dataset: str, model_name: str, metrics: dict[str, Any]) -> None:
    path = METRICS_DIR / "comparison.json"
    comparison = read_json(path, {})
    comparison[f"{dataset}_{model_name}"] = {"dataset": dataset, "model": model_name, "metrics": metrics}
    write_json(path, comparison)


def load_all_metrics() -> dict[str, Any]:
    result = {}
    for path in METRICS_DIR.glob("*metrics.json"):
        result[path.stem] = read_json(path, {})
    result["comparison"] = read_json(METRICS_DIR / "comparison.json", {})
    return result


def load_trained_model(dataset: str, model_name: str):
    dataset = resolve_dataset_name(dataset, model_name)
    path = MODELS_DIR / f"{dataset}_{model_name}.pt"
    if not path.exists():
        return None
    checkpoint = torch.load(path, map_location="cpu")
    model = _make_model(model_name, checkpoint["num_products"], checkpoint.get("num_contexts", 0))
    model.load_state_dict(checkpoint["state_dict"])
    model.eval()
    return model, checkpoint


def _dataset_dir(dataset: str) -> Path:
    if dataset == "lstm_user_behavior":
        return LSTM_DATASET_DIR
    if dataset == "bilstm_user_behavior":
        return BILSTM_DATASET_DIR
    if dataset == "rnn_user_behavior":
        return RNN_DATASET_DIR
    if dataset == "session_shopping":
        return DATASET2_DIR
    return DATASET1_DIR


def _make_model(model_name: str, num_products: int, num_contexts: int = 0):
    if model_name == "bilstm":
        return BiLSTMRecommender(num_products, num_contexts=num_contexts)
    if model_name == "rnn":
        return RNNRecommender(num_products, num_contexts=num_contexts)
    return LSTMRecommender(num_products, num_contexts=num_contexts)


def resolve_dataset_name(dataset: str | None, model_name: str) -> str:
    if not dataset or dataset in {"auto", "user_behavior"}:
        return MODEL_DATASETS.get(model_name, "lstm_user_behavior")
    return dataset
