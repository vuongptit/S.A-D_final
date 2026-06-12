import html
import json
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]
METRICS_DIR = BASE_DIR / "artifacts" / "metrics"
REPORTS_DIR = BASE_DIR / "artifacts" / "reports"
COMPARISON_PATH = METRICS_DIR / "comparison.json"
REPORT_PATH = REPORTS_DIR / "model_comparison.html"

MODEL_COLORS = {
    "lstm": "#2563eb",
    "bilstm": "#7c3aed",
    "rnn": "#059669",
}

PRIMARY_METRICS = [
    ("ndcg@5", "NDCG@5"),
    ("accuracy", "Accuracy"),
    ("recall@5", "Recall@5"),
    ("precision@5", "Precision@5"),
    ("hitrate@5", "HitRate@5"),
]


def main() -> None:
    comparison = read_comparison()
    rows = normalized_rows(comparison)
    if not rows:
        raise SystemExit(f"No model metrics found at {COMPARISON_PATH}")

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(render_html(rows), encoding="utf-8")
    print(f"Created {REPORT_PATH}")


def read_comparison() -> dict[str, Any]:
    if not COMPARISON_PATH.exists():
        return {}
    return json.loads(COMPARISON_PATH.read_text(encoding="utf-8"))


def normalized_rows(comparison: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for key, item in comparison.items():
        metrics = item.get("metrics", {})
        model = item.get("model") or key.rsplit("_", 1)[-1]
        rows.append(
            {
                "key": key,
                "model": model.upper(),
                "model_id": model,
                "dataset": item.get("dataset") or "",
                "metrics": metrics,
            }
        )
    return sorted(rows, key=lambda row: ["lstm", "bilstm", "rnn"].index(row["model_id"]) if row["model_id"] in {"lstm", "bilstm", "rnn"} else 99)


def render_html(rows: list[dict[str, Any]]) -> str:
    best_model = max(rows, key=lambda row: row["metrics"].get("ndcg@5", 0))
    css = render_css()
    summary_cards = render_summary_cards(rows)
    table = render_table(rows)
    bar_charts = "\n".join(render_bar_chart(rows, metric_key, label) for metric_key, label in PRIMARY_METRICS)
    learning_curve = render_learning_curve(rows)
    json_blob = html.escape(json.dumps(rows, ensure_ascii=False, indent=2))

    return f"""<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>So sánh mô hình gợi ý sản phẩm</title>
  <style>{css}</style>
</head>
<body>
  <main class="page">
    <section class="hero">
      <p class="eyebrow">AI Service Metrics</p>
      <h1>So sánh 3 mô hình gợi ý sản phẩm</h1>
      <p class="subtitle">Nguồn dữ liệu: <code>{html.escape(str(COMPARISON_PATH.relative_to(BASE_DIR)))}</code></p>
      <div class="winner">Mô hình tốt nhất theo NDCG@5: <strong>{best_model["model"]}</strong> ({percent(best_model["metrics"].get("ndcg@5"))})</div>
    </section>

    <section class="cards" aria-label="Tóm tắt mô hình">
      {summary_cards}
    </section>

    <section class="panel">
      <h2>Bảng so sánh</h2>
      {table}
    </section>

    <section class="grid">
      {bar_charts}
    </section>

    <section class="panel">
      <h2>Learning curve theo epoch</h2>
      {learning_curve}
    </section>

    <details class="panel raw">
      <summary>Dữ liệu metrics gốc</summary>
      <pre>{json_blob}</pre>
    </details>
  </main>
</body>
</html>
"""


def render_summary_cards(rows: list[dict[str, Any]]) -> str:
    cards = []
    for row in rows:
        metrics = row["metrics"]
        cards.append(
            f"""
      <article class="card" style="--accent:{MODEL_COLORS.get(row['model_id'], '#111827')}">
        <div class="model">{html.escape(row["model"])}</div>
        <div class="score">{percent(metrics.get("ndcg@5"))}</div>
        <div class="muted">NDCG@5</div>
        <dl>
          <div><dt>Accuracy</dt><dd>{percent(metrics.get("accuracy"))}</dd></div>
          <div><dt>Loss</dt><dd>{number(metrics.get("loss"))}</dd></div>
          <div><dt>Best epoch</dt><dd>{metrics.get("best_epoch", "-")}</dd></div>
        </dl>
      </article>
"""
        )
    return "\n".join(cards)


def render_table(rows: list[dict[str, Any]]) -> str:
    header = "".join(f"<th>{label}</th>" for _, label in PRIMARY_METRICS)
    body = []
    for row in rows:
        metrics = row["metrics"]
        cells = "".join(f"<td>{percent(metrics.get(key))}</td>" for key, _ in PRIMARY_METRICS)
        test_ndcg = percent(metrics.get("test", {}).get("ndcg@5"))
        body.append(
            f"""
        <tr>
          <th><span class="dot" style="background:{MODEL_COLORS.get(row['model_id'], '#111827')}"></span>{html.escape(row["model"])}</th>
          <td>{html.escape(row["dataset"])}</td>
          {cells}
          <td>{test_ndcg}</td>
          <td>{number(metrics.get("loss"))}</td>
        </tr>
"""
        )
    return f"""
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>Model</th><th>Dataset</th>{header}<th>Test NDCG@5</th><th>Loss</th></tr>
          </thead>
          <tbody>{''.join(body)}</tbody>
        </table>
      </div>
"""


def render_bar_chart(rows: list[dict[str, Any]], metric_key: str, label: str) -> str:
    values = [float(row["metrics"].get(metric_key, 0) or 0) for row in rows]
    max_value = max(values + [1.0])
    bars = []
    for row, value in zip(rows, values):
        width = max(2, value / max_value * 100)
        color = MODEL_COLORS.get(row["model_id"], "#111827")
        bars.append(
            f"""
        <div class="bar-row">
          <div class="bar-label">{html.escape(row["model"])}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{width:.2f}%;background:{color}"></div></div>
          <div class="bar-value">{percent(value)}</div>
        </div>
"""
        )
    return f"""
      <article class="panel chart">
        <h2>{html.escape(label)}</h2>
        {''.join(bars)}
      </article>
"""


def render_learning_curve(rows: list[dict[str, Any]]) -> str:
    width = 920
    height = 340
    pad_left = 56
    pad_right = 24
    pad_top = 28
    pad_bottom = 44
    metrics = ["val_ndcg@5", "val_accuracy"]
    all_values = [
        point.get(metric, 0)
        for row in rows
        for point in row["metrics"].get("history", [])
        for metric in metrics
    ]
    max_value = max(all_values + [1])
    min_value = min(all_values + [0])
    if max_value == min_value:
        max_value = min_value + 1

    def x_pos(epoch: int, total: int) -> float:
        if total <= 1:
            return pad_left
        return pad_left + (epoch - 1) / (total - 1) * (width - pad_left - pad_right)

    def y_pos(value: float) -> float:
        return pad_top + (max_value - value) / (max_value - min_value) * (height - pad_top - pad_bottom)

    lines = []
    legend = []
    for row in rows:
        history = row["metrics"].get("history", [])
        color = MODEL_COLORS.get(row["model_id"], "#111827")
        points = [(x_pos(item["epoch"], len(history)), y_pos(item.get("val_ndcg@5", 0))) for item in history]
        if points:
            lines.append(svg_polyline(points, color))
            lines.extend(svg_dot(x, y, color) for x, y in points)
        legend.append(f'<span><i style="background:{color}"></i>{html.escape(row["model"])} val NDCG@5</span>')

    y_ticks = []
    for index in range(5):
        value = min_value + (max_value - min_value) * index / 4
        y = y_pos(value)
        y_ticks.append(f'<line x1="{pad_left}" y1="{y:.2f}" x2="{width - pad_right}" y2="{y:.2f}" class="grid-line" />')
        y_ticks.append(f'<text x="{pad_left - 12}" y="{y + 4:.2f}" text-anchor="end">{percent(value)}</text>')

    return f"""
      <div class="legend">{''.join(legend)}</div>
      <svg viewBox="0 0 {width} {height}" role="img" aria-label="Learning curve">
        <rect width="{width}" height="{height}" rx="8" fill="#ffffff" />
        {''.join(y_ticks)}
        <line x1="{pad_left}" y1="{height - pad_bottom}" x2="{width - pad_right}" y2="{height - pad_bottom}" class="axis" />
        <line x1="{pad_left}" y1="{pad_top}" x2="{pad_left}" y2="{height - pad_bottom}" class="axis" />
        {''.join(lines)}
        <text x="{pad_left}" y="{height - 12}">Epoch</text>
      </svg>
"""


def svg_polyline(points: list[tuple[float, float]], color: str) -> str:
    joined = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    return f'<polyline points="{joined}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />'


def svg_dot(x: float, y: float, color: str) -> str:
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4" fill="{color}" />'


def percent(value: Any) -> str:
    try:
        return f"{float(value) * 100:.2f}%"
    except (TypeError, ValueError):
        return "-"


def number(value: Any) -> str:
    try:
        return f"{float(value):.4f}"
    except (TypeError, ValueError):
        return "-"


def render_css() -> str:
    return """
    :root {
      color-scheme: light;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #f4f6f8;
      color: #111827;
    }
    * { box-sizing: border-box; }
    body { margin: 0; background: #f4f6f8; }
    .page { width: min(1180px, calc(100% - 32px)); margin: 0 auto; padding: 32px 0 48px; }
    .hero { background: #111827; color: #fff; border-radius: 8px; padding: 28px; box-shadow: 0 18px 50px rgba(15, 23, 42, .16); }
    .eyebrow { margin: 0 0 8px; color: #facc15; font-weight: 800; text-transform: uppercase; font-size: 12px; letter-spacing: 0; }
    h1 { margin: 0; font-size: clamp(28px, 4vw, 42px); line-height: 1.1; letter-spacing: 0; }
    h2 { margin: 0 0 16px; font-size: 18px; letter-spacing: 0; }
    .subtitle { color: #d1d5db; margin: 12px 0 0; }
    code { background: rgba(255,255,255,.12); padding: 2px 6px; border-radius: 4px; }
    .winner { margin-top: 20px; display: inline-flex; gap: 8px; align-items: center; background: #facc15; color: #111827; border-radius: 6px; padding: 10px 12px; font-weight: 700; }
    .cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin: 20px 0; }
    .card, .panel { background: #fff; border: 1px solid #e5e7eb; border-radius: 8px; box-shadow: 0 10px 32px rgba(15, 23, 42, .08); }
    .card { padding: 20px; border-top: 5px solid var(--accent); }
    .model { font-size: 13px; font-weight: 900; color: var(--accent); }
    .score { margin-top: 8px; font-size: 34px; line-height: 1; font-weight: 900; }
    .muted { margin-top: 4px; color: #6b7280; font-weight: 700; font-size: 13px; }
    dl { margin: 18px 0 0; display: grid; gap: 8px; }
    dl div { display: flex; justify-content: space-between; gap: 16px; font-size: 14px; }
    dt { color: #6b7280; }
    dd { margin: 0; font-weight: 800; }
    .panel { padding: 20px; margin-top: 20px; }
    .grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
    .chart { margin-top: 0; }
    .bar-row { display: grid; grid-template-columns: 76px 1fr 76px; gap: 12px; align-items: center; margin: 12px 0; }
    .bar-label, .bar-value { font-size: 13px; font-weight: 800; color: #374151; }
    .bar-value { text-align: right; }
    .bar-track { height: 16px; background: #eef2f7; border-radius: 999px; overflow: hidden; }
    .bar-fill { height: 100%; border-radius: 999px; }
    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; min-width: 860px; }
    th, td { padding: 12px 10px; border-bottom: 1px solid #e5e7eb; text-align: left; font-size: 14px; white-space: nowrap; }
    thead th { color: #6b7280; font-size: 12px; text-transform: uppercase; }
    tbody th { font-size: 14px; }
    .dot { display: inline-block; width: 10px; height: 10px; border-radius: 999px; margin-right: 8px; }
    svg { width: 100%; height: auto; border: 1px solid #e5e7eb; border-radius: 8px; }
    svg text { fill: #6b7280; font-size: 12px; font-weight: 700; }
    .axis { stroke: #9ca3af; stroke-width: 1; }
    .grid-line { stroke: #e5e7eb; stroke-width: 1; }
    .legend { display: flex; flex-wrap: wrap; gap: 14px; margin-bottom: 14px; color: #374151; font-size: 13px; font-weight: 800; }
    .legend span { display: inline-flex; align-items: center; gap: 6px; }
    .legend i { width: 12px; height: 12px; border-radius: 999px; display: inline-block; }
    .raw pre { overflow: auto; background: #111827; color: #e5e7eb; border-radius: 8px; padding: 16px; }
    summary { cursor: pointer; font-weight: 900; }
    @media (max-width: 900px) {
      .cards, .grid { grid-template-columns: 1fr; }
      .hero { padding: 22px; }
    }
    """


if __name__ == "__main__":
    main()
