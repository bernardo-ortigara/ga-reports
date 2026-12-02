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
    "top_pages": [
        {"label": "/ (página inicial)", "value": "2.104", "share": 100},
        {"label": "/tratamentos", "value": "968", "share": 46},
        {"label": "/tratamentos/implante-dentario", "value": "742", "share": 35},
        {"label": "/agendar-consulta", "value": "586", "share": 28},
        {"label": "/equipe", "value": "391", "share": 19},
    ],
    "channels": [
        {"label": "Busca orgânica", "value": "1.087", "share": 100},
        {"label": "Direto", "value": "512", "share": 47},
        {"label": "Redes sociais", "value": "384", "share": 35},
        {"label": "Busca paga", "value": "236", "share": 22},
        {"label": "Sites de referência", "value": "128", "share": 12},
        {"label": "E-mail", "value": "68", "share": 6},
    ],
    "devices": [
        {"label": "Celular", "value": "1.691", "share": 100},
        {"label": "Computador", "value": "652", "share": 39},
        {"label": "Tablet", "value": "72", "share": 4},
    ],
})
Path("output").mkdir(exist_ok=True)
Path("output/preview.html").write_text(html, encoding="utf-8")
print("Prévia salva em output/preview.html")