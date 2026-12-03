from pathlib import Path

from app.analytics.fake import FakeAnalyticsProvider
from app.reporting.periods import Period
from app.reporting.report import build_context, render_report

data = FakeAnalyticsProvider().fetch_report("123", Period(2026, 11))
html = render_report(build_context("Clínica Sorriso", data))

Path("output").mkdir(exist_ok=True)
Path("output/preview.html").write_text(html, encoding="utf-8")
print("Prévia salva em output/preview.html")