from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.analytics.base import RankedItem
from app.formatting import compute_change, format_number

TEMPLATES_DIR = Path(__file__).parent / "templates"

env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=select_autoescape(["html"]),
)


def render_report(context: dict) -> str:
    template = env.get_template("report.html")
    return template.render(**context)


def build_kpi(label: str, value: str, current: float, previous: float) -> dict:
    change = compute_change(current, previous)
    if change is None:
        return {"label": label, "value": value, "direction": "flat", "change": "–"}
    return {"label": label, "value": value, "direction": change.direction, "change": change.text}


def build_ranking(items: list[RankedItem]) -> list[dict]:
    if not items:
        return []
    top = items[0].value or 1
    return [
        {"label": item.label, "value": format_number(item.value), "share": round(item.value / top * 100)}
        for item in items
    ]