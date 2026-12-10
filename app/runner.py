from app.analytics.base import AnalyticsProvider
from app.db.models import Client
from app.mailer import Attachment, Mailer
from app.reporting.pdf import render_pdf
from app.reporting.periods import Period
from app.reporting.report import build_context, render_report
from app.storage.base import ReportStorage
from dataclasses import dataclass
from html import escape
from app.db.history import ReportHistory

@dataclass
class ClientResult:
    client_name: str
    success: bool
    email_id: str | None = None
    error: str | None = None
    skipped: bool = False

@dataclass
class SentReport:
    email_id: str
    pdf_path: str

class ReportRunner:
    def __init__(self, provider: AnalyticsProvider, mailer: Mailer, history: ReportHistory, storage: ReportStorage):
        self.provider = provider
        self.mailer = mailer
        self.history = history
        self.storage = storage

    def send_report(self, client: Client, period: Period) -> SentReport:
        data = self.provider.fetch_report(client.ga_property_id, period)
        html = render_report(build_context(client.name, data))
        pdf = render_pdf(html)
        # Stored before sending: if the upload fails, no email goes out.
        pdf_path = self.storage.save(client, period, pdf)
        attachment = Attachment(filename=f"relatorio-{client.slug}-{period.key}.pdf", content=pdf)
        emails = [recipient.email for recipient in client.recipients]
        subject = f"Relatório do site - {period.label}"
        email_id = self.mailer.send(to=emails, subject=subject, html=html, attachment=attachment)
        return SentReport(email_id=email_id, pdf_path=pdf_path)

    def run(self, clients: list[Client], period: Period, force: bool = False) -> list[ClientResult]:
        results = []
        for client in clients:
            if not force and self.history.was_sent(client.id, period.key):
                results.append(ClientResult(client.name, success=True, skipped=True))
                continue

            try:
                sent = self.send_report(client, period)
                self.history.record_sent(client.id, period.key, sent.email_id, pdf_path=sent.pdf_path)
                results.append(ClientResult(client.name, success=True, email_id=sent.email_id))
            except Exception as error:
                message = f"{type(error).__name__}: {error}"
                self.history.record_failed(client.id, period.key, message)
                results.append(ClientResult(client.name, success=False, error=message))
        return results

    def send_summary(self, results: list[ClientResult], period: Period, admin_email: str) -> None:
        sent = [r for r in results if r.success and not r.skipped]
        skipped = [r for r in results if r.skipped]
        failed = [r for r in results if not r.success]

        lines = [f"<p>✅ {escape(r.client_name)}</p>" for r in sent]
        lines += [f"<p>❌ {escape(r.client_name)}: {escape(r.error)}</p>" for r in failed]

        subject = f"[GA Reports] {period.label}: {len(sent)} enviados, {len(failed)} falharam"
        html = f"<h2>Relatórios de {period.label}</h2>" + "".join(lines)
        self.mailer.send(to=[admin_email], subject=subject, html=html)

    




