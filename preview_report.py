from pathlib import Path

from app.report import render_report

html = render_report({
    "client_name": "Clínica Sorriso",
    "period_label": "novembro de 2026",
    "previous_month": "outubro",
})
Path("output").mkdir(exist_ok=True)
Path("output/preview.html").write_text(html, encoding="utf-8")
print("Prévia salva em output/preview.html")