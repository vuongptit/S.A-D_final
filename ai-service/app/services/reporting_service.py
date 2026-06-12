from collections import Counter
from html import escape
from typing import Any

from app.services.path_service import DATASET1_DIR, DATASET2_DIR, METRICS_DIR, PROCESSED_DIR, REPORTS_DIR, ensure_ai_dirs
from app.utils.file_utils import read_json, write_json

PRIMARY = "#FECE14"
BLACK = "#111827"
MUTED = "#6B7280"
GRID = "#E5E7EB"
SUCCESS = "#16A34A"
WARNING = "#D97706"
DANGER = "#DC2626"


def generate_professional_report() -> dict[str, Any]:
    ensure_ai_dirs()
    summary = _summary()
    charts = {
        "model_accuracy.svg": _bar_chart(
            "Model accuracy",
            [(row["label"], row["accuracy"]) for row in summary["models"]],
            max_value=1.0,
            value_suffix="",
        ),
        "ranking_quality.svg": _grouped_metric_chart(summary["models"], ["hitrate@5", "ndcg@5", "precision@5"]),
        "training_loss.svg": _bar_chart(
            "Training loss",
            [(row["label"], row["loss"]) for row in summary["models"]],
            max_value=max(row["loss"] for row in summary["models"]) or 1,
            value_suffix="",
            lower_is_better=True,
        ),
        "product_categories.svg": _bar_chart(
            "Product catalog by category",
            summary["product_categories"],
            max_value=max(value for _, value in summary["product_categories"]) or 1,
            value_suffix="",
        ),
        "behavior_actions.svg": _bar_chart(
            "User behavior action mix",
            summary["behavior_actions"],
            max_value=max(value for _, value in summary["behavior_actions"]) or 1,
            value_suffix="",
        ),
        "session_intents.svg": _bar_chart(
            "Session intent distribution",
            summary["session_intents"],
            max_value=max(value for _, value in summary["session_intents"]) or 1,
            value_suffix="",
        ),
        "session_actions.svg": _bar_chart(
            "Session action mix",
            summary["session_actions"],
            max_value=max(value for _, value in summary["session_actions"]) or 1,
            value_suffix="",
        ),
        "persona_mix.svg": _bar_chart(
            "User persona mix",
            summary["persona_mix"],
            max_value=max(value for _, value in summary["persona_mix"]) or 1,
            value_suffix="",
        ),
    }
    for filename, svg in charts.items():
        (REPORTS_DIR / filename).write_text(svg, encoding="utf-8")
    html = _html(summary, list(charts))
    (REPORTS_DIR / "index.html").write_text(html, encoding="utf-8")
    write_json(REPORTS_DIR / "summary.json", summary)
    return {"status": "ok", "report": str(REPORTS_DIR / "index.html"), "charts": list(charts), "summary": summary}


def _summary() -> dict[str, Any]:
    products = read_json(PROCESSED_DIR / "products.json", [])
    users = read_json(PROCESSED_DIR / "users.json", [])
    events = read_json(DATASET1_DIR / "events.json", [])
    sessions = read_json(DATASET2_DIR / "sessions.json", [])
    session_events = read_json(DATASET2_DIR / "session_events.json", [])
    comparison = read_json(METRICS_DIR / "comparison.json", {})
    models = []
    for key, item in comparison.items():
        metrics = item.get("metrics", {})
        models.append(
            {
                "key": key,
                "label": f"{item.get('dataset', '').replace('_', ' ').title()} {item.get('model', '').upper()}",
                "dataset": item.get("dataset"),
                "model": item.get("model"),
                "accuracy": float(metrics.get("accuracy", 0)),
                "precision@5": float(metrics.get("precision@5", 0)),
                "recall@5": float(metrics.get("recall@5", 0)),
                "hitrate@5": float(metrics.get("hitrate@5", 0)),
                "ndcg@5": float(metrics.get("ndcg@5", 0)),
                "loss": float(metrics.get("loss", 0)),
                "epochs": int(metrics.get("epochs", 0)),
            }
        )
    best_accuracy = max(models, key=lambda row: row["accuracy"], default=None)
    best_ndcg = max(models, key=lambda row: row["ndcg@5"], default=None)
    return {
        "counts": {
            "products": len(products),
            "users": len(users),
            "behavior_events": len(events),
            "sessions": len(sessions),
            "session_events": len(session_events),
            "models_trained": len(models),
        },
        "models": models,
        "best_accuracy": best_accuracy,
        "best_ndcg": best_ndcg,
        "product_categories": Counter(p.get("category", "unknown") for p in products).most_common(),
        "behavior_actions": Counter(e.get("action", "unknown") for e in events).most_common(),
        "session_intents": Counter(s.get("intent", "unknown") for s in sessions).most_common(),
        "session_actions": Counter(e.get("action", "unknown") for e in session_events).most_common(),
        "persona_mix": Counter(u.get("shopping_persona", "unknown") for u in users).most_common(),
    }


def _bar_chart(title: str, rows: list[tuple[str, float]], max_value: float, value_suffix: str = "", lower_is_better: bool = False) -> str:
    width = 980
    bar_h = 24
    gap = 12
    left = 250
    top = 70
    height = top + len(rows) * (bar_h + gap) + 38
    parts = [_svg_header(width, height), f'<text x="24" y="36" class="title">{escape(title)}</text>']
    for idx, (label, value) in enumerate(rows):
        y = top + idx * (bar_h + gap)
        bar_w = int((width - left - 70) * (float(value) / max_value)) if max_value else 0
        color = SUCCESS if lower_is_better else PRIMARY
        parts.append(f'<text x="24" y="{y + 17}" class="label">{escape(str(label))}</text>')
        parts.append(f'<rect x="{left}" y="{y}" width="{width - left - 70}" height="{bar_h}" rx="4" fill="{GRID}"/>')
        parts.append(f'<rect x="{left}" y="{y}" width="{bar_w}" height="{bar_h}" rx="4" fill="{color}"/>')
        parts.append(f'<text x="{left + bar_w + 10}" y="{y + 17}" class="value">{_fmt(value)}{value_suffix}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def _grouped_metric_chart(models: list[dict[str, Any]], metrics: list[str]) -> str:
    width = 980
    height = 360
    left = 80
    bottom = 285
    group_w = 190
    bar_w = 34
    colors = [PRIMARY, SUCCESS, WARNING]
    parts = [_svg_header(width, height), '<text x="24" y="36" class="title">Ranking quality by experiment</text>']
    for grid in [0, 0.25, 0.5, 0.75, 1.0]:
        y = bottom - int(grid * 220)
        parts.append(f'<line x1="{left}" x2="930" y1="{y}" y2="{y}" stroke="{GRID}"/>')
        parts.append(f'<text x="28" y="{y + 4}" class="axis">{grid:.2f}</text>')
    for idx, model in enumerate(models):
        base_x = left + 40 + idx * group_w
        for midx, metric in enumerate(metrics):
            value = model.get(metric, 0)
            h = int(value * 220)
            x = base_x + midx * (bar_w + 6)
            parts.append(f'<rect x="{x}" y="{bottom - h}" width="{bar_w}" height="{h}" rx="4" fill="{colors[midx]}"/>')
        parts.append(f'<text x="{base_x - 20}" y="318" class="small">{escape(model["dataset"].replace("_", " "))}</text>')
        parts.append(f'<text x="{base_x + 8}" y="338" class="small strong">{escape(model["model"].upper())}</text>')
    for midx, metric in enumerate(metrics):
        x = 700 + midx * 90
        parts.append(f'<rect x="{x}" y="22" width="12" height="12" fill="{colors[midx]}"/>')
        parts.append(f'<text x="{x + 18}" y="33" class="small">{metric}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def _html(summary: dict[str, Any], charts: list[str]) -> str:
    counts = summary["counts"]
    model_rows = "\n".join(
        "<tr>"
        f"<td>{escape(row['label'])}</td><td>{_pct(row['accuracy'])}</td><td>{_pct(row['hitrate@5'])}</td>"
        f"<td>{_pct(row['ndcg@5'])}</td><td>{_fmt(row['loss'])}</td><td>{row['epochs']}</td>"
        "</tr>"
        for row in summary["models"]
    )
    cards = "".join(
        f'<section class="card"><span>{label}</span><strong>{value:,}</strong></section>'
        for label, value in [
            ("Products", counts["products"]),
            ("Users", counts["users"]),
            ("Behavior events", counts["behavior_events"]),
            ("Sessions", counts["sessions"]),
            ("Session events", counts["session_events"]),
            ("Models trained", counts["models_trained"]),
        ]
    )
    chart_imgs = "\n".join(f'<figure><img src="{name}" alt="{escape(name)}"></figure>' for name in charts)
    best_accuracy = summary.get("best_accuracy") or {}
    best_ndcg = summary.get("best_ndcg") or {}
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI Service Experiment Report</title>
  <style>
    :root {{ --primary:{PRIMARY}; --text:{BLACK}; --muted:{MUTED}; --surface:#fff; --line:{GRID}; --success:{SUCCESS}; }}
    * {{ box-sizing: border-box; }}
    body {{ margin:0; font-family:Poppins, Inter, Arial, sans-serif; color:var(--text); background:#F8FAFC; }}
    header {{ background:#000; color:#fff; padding:32px; border-bottom:6px solid var(--primary); }}
    header p {{ color:#D1D5DB; margin:8px 0 0; max-width:900px; line-height:1.55; }}
    main {{ max-width:1180px; margin:0 auto; padding:24px; }}
    h1 {{ margin:0; font-size:32px; letter-spacing:0; }}
    h2 {{ font-size:20px; margin:28px 0 12px; }}
    .cards {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(170px, 1fr)); gap:12px; }}
    .card {{ background:#fff; border:1px solid var(--line); border-radius:8px; padding:16px; }}
    .card span {{ display:block; color:var(--muted); font-size:13px; }}
    .card strong {{ display:block; margin-top:8px; font-size:26px; }}
    .insight {{ background:#fff; border-left:6px solid var(--primary); padding:16px; border-radius:8px; line-height:1.6; }}
    .charts {{ display:grid; grid-template-columns:1fr; gap:16px; }}
    figure {{ margin:0; background:#fff; border:1px solid var(--line); border-radius:8px; padding:12px; overflow:auto; }}
    img {{ width:100%; min-width:720px; display:block; }}
    table {{ width:100%; border-collapse:collapse; background:#fff; border:1px solid var(--line); border-radius:8px; overflow:hidden; }}
    th, td {{ padding:12px; border-bottom:1px solid var(--line); text-align:left; font-size:14px; }}
    th {{ background:#111827; color:#fff; font-weight:600; }}
    tr:last-child td {{ border-bottom:0; }}
    code {{ font-family:"IBM Plex Mono", Consolas, monospace; background:#F3F4F6; padding:2px 6px; border-radius:4px; }}
  </style>
</head>
<body>
  <header>
    <h1>AI Service Experiment Report</h1>
    <p>Generated from the current pipeline artifacts: synthetic commerce data, LSTM/BiLSTM training metrics, vector search artifacts, and graph fallback outputs.</p>
  </header>
  <main>
    <section class="cards">{cards}</section>
    <h2>Executive Summary</h2>
    <section class="insight">
      Best accuracy: <strong>{escape(best_accuracy.get("label", "n/a"))}</strong> at <strong>{_pct(best_accuracy.get("accuracy", 0))}</strong>.
      Best NDCG@5: <strong>{escape(best_ndcg.get("label", "n/a"))}</strong> at <strong>{_pct(best_ndcg.get("ndcg@5", 0))}</strong>.
      Neo4j can be rebuilt with <code>docker compose up neo4j</code>; current graph recommendations have a file fallback.
    </section>
    <h2>Model Comparison</h2>
    <table>
      <thead><tr><th>Experiment</th><th>Accuracy</th><th>HitRate@5</th><th>NDCG@5</th><th>Loss</th><th>Epochs</th></tr></thead>
      <tbody>{model_rows}</tbody>
    </table>
    <h2>Charts</h2>
    <section class="charts">{chart_imgs}</section>
  </main>
</body>
</html>"""


def _svg_header(width: int, height: int) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<style>
  .title {{ font: 700 22px Poppins, Arial, sans-serif; fill: {BLACK}; }}
  .label {{ font: 500 13px Poppins, Arial, sans-serif; fill: {BLACK}; }}
  .value {{ font: 600 13px Poppins, Arial, sans-serif; fill: {BLACK}; }}
  .axis,.small {{ font: 500 12px Poppins, Arial, sans-serif; fill: {MUTED}; }}
  .strong {{ fill: {BLACK}; font-weight: 700; }}
</style>
<rect width="100%" height="100%" fill="#FFFFFF"/>"""


def _fmt(value: float) -> str:
    if abs(value) >= 100:
        return f"{value:,.0f}"
    if abs(value) >= 10:
        return f"{value:,.1f}"
    return f"{value:,.4f}".rstrip("0").rstrip(".")


def _pct(value: float) -> str:
    return f"{float(value) * 100:.1f}%"
