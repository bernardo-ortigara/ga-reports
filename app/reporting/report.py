from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.analytics.base import RankedItem, ReportData
from app.reporting.formatting import compute_change, format_duration, format_number, format_percent

import css_inline

TEMPLATES_DIR = Path(__file__).parent / "templates"

env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=select_autoescape(["html"]),
)

inliner = css_inline.CSSInliner(keep_style_tags=True)


def render_report(context: dict) -> str:
    template = env.get_template("report.html")
    html = template.render(**context)
    return inliner.inline(html)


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

def build_context(client_name: str, data: ReportData) -> dict:
    t = data.totals
    p = data.previous_totals
    return {
        "client_name": client_name,
        "period_label": data.period.label,
        "previous_month": data.period.previous().month_name,
        "kpis": [
            build_kpi("Visitantes", format_number(t.active_users), t.active_users, p.active_users),
            build_kpi("Novos visitantes", format_number(t.new_users), t.new_users, p.new_users),
            build_kpi("Visitas", format_number(t.sessions), t.sessions, p.sessions),
            build_kpi("Páginas vistas", format_number(t.page_views), t.page_views, p.page_views),
            build_kpi("Tempo médio por visita", format_duration(t.avg_session_duration),
                      t.avg_session_duration, p.avg_session_duration),
            build_kpi("Taxa de engajamento", format_percent(t.engagement_rate),
                      t.engagement_rate, p.engagement_rate),
        ],
        "top_pages": build_ranking(data.top_pages),
        "channels": build_ranking(data.channels),
        "devices": build_ranking(data.devices),
    }