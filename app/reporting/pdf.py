from weasyprint import CSS, HTML
from weasyprint.urls import URLFetcher

# The email template is not changed for the PDF. This only sets up the page
# and fixes what WeasyPrint reads differently from email clients: it ignores
# max-width on tables, carries the outer align="center" into the cards, and
# would otherwise split a card across two pages.
PAGE_CSS = CSS(string="""
    @page { size: A4; margin: 10mm 0; background-color: #f1ece7; }
    .container { width: 600px !important; margin: 0 auto; text-align: left; }
    tr { break-inside: avoid; }
""")


def render_pdf(html: str, url_fetcher: URLFetcher | None = None) -> bytes:
    # Images come from the public bucket over HTTPS, like in the email.
    # Other protocols (such as file://) are refused.
    fetcher = url_fetcher or URLFetcher(allowed_protocols={"https"})
    document = HTML(string=html, url_fetcher=fetcher)
    # presentational_hints: honor width, align and bgcolor attributes, which
    # the email layout relies on.
    return document.write_pdf(stylesheets=[PAGE_CSS], presentational_hints=True)
