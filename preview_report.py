from pathlib import Path

from app.report import render_report

html = render_report({
    "client_name": "Clínica Sorriso",
    "period_label": "novembro de 2026",
    "previous_month": "outubro",
    "kpis": [
        {"label": "Visitantes", "value": "1.842", "direction": "up", "change": "+12%"},
        {"label": "Novos visitantes", "value": "1.376", "direction": "up", "change": "+9%"},
        {"label": "Visitas", "value": "2.415", "direction": "up", "change": "+11%"},
        {"label": "Páginas vistas", "value": "6.038", "direction": "down", "change": "−5%"},
        {"label": "Tempo médio por visita", "value": "1min 52s", "direction": "up", "change": "+8%"},
        {"label": "Taxa de engajamento", "value": "62,4%", "direction": "down", "change": "−1,9 ponto"},
    ],
})
Path("output").mkdir(exist_ok=True)
Path("output/preview.html").write_text(html, encoding="utf-8")
print("Prévia salva em output/preview.html")