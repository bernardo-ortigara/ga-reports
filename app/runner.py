from app.analytics.base import AnalyticsProvider
from app.db.models import Client
from app.mailer import Mailer
from app.reporting.periods import Period
from app.reporting.report import build_context, render_report
from dataclasses import dataclass
from html import escape

@dataclass
class ClientResult:
    client_name: str
    success: bool
    email_id: str | None = None
    error: str | None = None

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

    def run(self, clients: list[Client], period: Period) -> list[ClientResult]:
        results = []
        for client in clients:
            try:
                email_id = self.send_report(client, period)
                results.append(ClientResult(client.name, success = True, email_id=email_id))
            except Exception as error:
                message = f"{type(error).__name__}: {error}"
                results.append(ClientResult(client.name, success=False, error=message))
        return results

    def send_summary(self, results: list[ClientResult], period: Period, admin_email: str) -> None:
        sent = [r for r in results if r.success]
        failed = [r for r in results if not r.success]

        lines = [f"<p>✅ {escape(r.client_name)}</p>" for r in sent]
        lines += [f"<p>❌ {escape(r.client_name)}: {escape(r.error)}</p>" for r in failed]

        subject = f"[GA Reports] {period.label}: {len(sent)} enviados, {len(failed)} falharam"
        html = f"<h2>Relatórios de {period.label}</h2>" + "".join(lines)
        self.mailer.send(to=[admin_email], subject=subject, html=html)

    




