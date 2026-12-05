from app.analytics.fake import FakeAnalyticsProvider
from app.db.models import Client, Recipient
from app.reporting.periods import Period
from app.runner import ReportRunner

NOVEMBER = Period(2026, 11)


class SpyMailer:
    def __init__(self):
        self.sent = []

    def send(self, to, subject, html):
        self.sent.append({"to": to, "subject": subject})
        return f"email-{len(self.sent)}"


def make_client(name: str, property_id: str, email: str) -> Client:
    return Client(name=name, slug=name.lower(), ga_property_id=property_id, recipients=[Recipient(email=email)])


def test_sends_one_email_per_client():
    mailer = SpyMailer()
    runner = ReportRunner(provider=FakeAnalyticsProvider(), mailer=mailer)
    clients = [make_client("Padaria", "111", "joao@padaria.com"), make_client("Clinica", "222", "ana@clinica.com")]

    results = runner.run(clients, NOVEMBER)

    assert [r.success for r in results] == [True, True]
    assert [m["to"] for m in mailer.sent] == [["joao@padaria.com"], ["ana@clinica.com"]]


def test_one_failing_client_does_not_stop_the_others():
    mailer = SpyMailer()
    runner = ReportRunner(provider=FakeAnalyticsProvider(), mailer=mailer)
    clients = [make_client("Loja", "000000000", "x@loja.com"), make_client("Padaria", "111", "joao@padaria.com")]

    results = runner.run(clients, NOVEMBER)

    assert results[0].success is False
    assert "FakeAnalyticsError" in results[0].error
    assert results[1].success is True
    assert len(mailer.sent) == 1


def test_summary_counts_sent_and_failed():
    mailer = SpyMailer()
    runner = ReportRunner(provider=FakeAnalyticsProvider(), mailer=mailer)
    clients = [make_client("Loja", "000000000", "x@loja.com"), make_client("Padaria", "111", "joao@padaria.com")]
    results = runner.run(clients, NOVEMBER)

    runner.send_summary(results, NOVEMBER, admin_email="admin@agencia.com")

    summary = mailer.sent[-1]
    assert summary["to"] == ["admin@agencia.com"]
    assert "1 enviados, 1 falharam" in summary["subject"]

def test_parse_reads_year_and_month():
    assert Period.parse("2026-10") == Period(2026, 10)