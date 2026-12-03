from app.analytics.base import AnalyticsProvider
from app.db.models import Client
from app.mailer import Mailer
from app.reporting.periods import Period
from app.reporting.report import build_context, render_report

class ReportRunner:
    def __init__(self, provider: AnalyticsProvider, mailer: Mailer):
        self.provider = provider
        self.mailer = mailer

    def send_report(self, client: Client, period: Period) -> str:
        data = self.provider.fetch_report(client.ga_property_id, period)
        html = render_report(build_context(client.name, data))
        emails = [recipient.email for recipient in client.recipients]
        subject = f"Relatório do site - {period.label}"
        return self.mailer.send(to=emails, subject=subject, html=html)



