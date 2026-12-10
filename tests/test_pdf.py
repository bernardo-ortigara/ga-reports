from weasyprint.urls import URLFetcher

from app.analytics.fake import FakeAnalyticsProvider
from app.reporting.pdf import render_pdf
from app.reporting.periods import Period
from app.reporting.report import build_context, render_report


class OfflineFetcher(URLFetcher):
    """Records the URLs WeasyPrint asks for and fetches nothing."""

    def __init__(self):
        super().__init__()
        self.requested = []

    def fetch(self, url, headers=None):
        self.requested.append(url)
        raise ValueError("no network in tests")


def make_report_html() -> str:
    data = FakeAnalyticsProvider().fetch_report("123", Period(2026, 11))
    return render_report(build_context("Clínica Sorriso", data))


def test_render_pdf_turns_the_report_html_into_a_pdf():
    pdf = render_pdf(make_report_html(), url_fetcher=OfflineFetcher())

    assert pdf.startswith(b"%PDF")


def test_render_pdf_loads_images_from_the_public_bucket():
    fetcher = OfflineFetcher()

    render_pdf(make_report_html(), url_fetcher=fetcher)

    assert fetcher.requested
    assert all(url.startswith("https://storage.googleapis.com/") for url in fetcher.requested)
