import pytest

from app.analytics.fake import FakeAnalyticsProvider
from app.db.models import Client, Recipient
from app.reporting.periods import Period
from app.runner import ReportRunner
from app.storage.base import report_pdf_path

NOVEMBER = Period(2026, 11)
FAKE_PDF = b"%PDF-fake"


@pytest.fixture(autouse=True)
def fake_render_pdf(monkeypatch):
    # The real WeasyPrint rendering is covered in test_pdf.py.
    monkeypatch.setattr("app.runner.render_pdf", lambda html: FAKE_PDF)


class SpyMailer:
    def __init__(self):
        self.sent = []

    def send(self, to, subject, html, attachment=None):
        self.sent.append({"to": to, "subject": subject, "attachment": attachment})
        return f"email-{len(self.sent)}"


class FakeStorage:
    def __init__(self, fail: bool = False):
        self.fail = fail
        self.saved = []

    def save(self, client, period, pdf):
        if self.fail:
            raise RuntimeError("upload failed")
        path = report_pdf_path(client, period)
        self.saved.append((path, pdf))
        return path

class FakeHistory:
    def __init__(self, already_sent: set[int] | None = None):
        self.already_sent = already_sent or set()
        self.records = []
        self.pdf_paths = {}

    def was_sent(self, client_id, period_key):
        return client_id in self.already_sent

    def record_sent(self, client_id, period_key, email_id, pdf_path=None):
        self.records.append((client_id, "sent"))
        self.pdf_paths[client_id] = pdf_path

    def record_failed(self, client_id, period_key, error):
        self.records.append((client_id, "failed"))


def make_client(name: str, property_id: str, email: str, client_id: int = 1) -> Client:
    return Client(id=client_id, name=name, slug=name.lower(), ga_property_id=property_id,
                  recipients=[Recipient(email=email)])


def test_sends_one_email_per_client():
    mailer = SpyMailer()
    runner = ReportRunner(provider=FakeAnalyticsProvider(), mailer=mailer, history=FakeHistory(), storage=FakeStorage())
    clients = [make_client("Padaria", "111", "joao@padaria.com"), make_client("Clinica", "222", "ana@clinica.com")]

    results = runner.run(clients, NOVEMBER)

    assert [r.success for r in results] == [True, True]
    assert [m["to"] for m in mailer.sent] == [["joao@padaria.com"], ["ana@clinica.com"]]


def test_one_failing_client_does_not_stop_the_others():
    mailer = SpyMailer()
    runner = ReportRunner(provider=FakeAnalyticsProvider(), mailer=mailer, history=FakeHistory(), storage=FakeStorage())
    clients = [make_client("Loja", "000000000", "x@loja.com"), make_client("Padaria", "111", "joao@padaria.com")]

    results = runner.run(clients, NOVEMBER)

    assert results[0].success is False
    assert "FakeAnalyticsError" in results[0].error
    assert results[1].success is True
    assert len(mailer.sent) == 1


def test_summary_counts_sent_and_failed():
    mailer = SpyMailer()
    runner = ReportRunner(provider=FakeAnalyticsProvider(), mailer=mailer, history=FakeHistory(), storage=FakeStorage())
    clients = [make_client("Loja", "000000000", "x@loja.com"), make_client("Padaria", "111", "joao@padaria.com")]
    results = runner.run(clients, NOVEMBER)

    runner.send_summary(results, NOVEMBER, admin_email="admin@agencia.com")

    summary = mailer.sent[-1]
    assert summary["to"] == ["admin@agencia.com"]
    assert "1 enviados, 1 falharam" in summary["subject"]

def test_parse_reads_year_and_month():
    assert Period.parse("2026-10") == Period(2026, 10)

def test_skips_clients_already_sent():
    mailer = SpyMailer()
    runner = ReportRunner(FakeAnalyticsProvider(), mailer, FakeHistory(already_sent={1}), FakeStorage())
    clients = [make_client("Padaria", "111", "joao@padaria.com", client_id=1),
               make_client("Clinica", "222", "ana@clinica.com", client_id=2)]

    results = runner.run(clients, NOVEMBER)

    assert results[0].skipped is True
    assert [m["to"] for m in mailer.sent] == [["ana@clinica.com"]]


def test_force_resends_even_if_already_sent():
    mailer = SpyMailer()
    runner = ReportRunner(FakeAnalyticsProvider(), mailer, FakeHistory(already_sent={1}), FakeStorage())
    clients = [make_client("Padaria", "111", "joao@padaria.com", client_id=1)]

    results = runner.run(clients, NOVEMBER, force=True)

    assert results[0].skipped is False
    assert len(mailer.sent) == 1


def test_records_sent_and_failed_in_history():
    history = FakeHistory()
    runner = ReportRunner(FakeAnalyticsProvider(), SpyMailer(), history, FakeStorage())
    clients = [make_client("Loja", "000000000", "x@loja.com", client_id=1),
               make_client("Padaria", "111", "joao@padaria.com", client_id=2)]

    runner.run(clients, NOVEMBER)

    assert history.records == [(1, "failed"), (2, "sent")]


def test_attaches_the_report_pdf_to_the_email():
    mailer = SpyMailer()
    runner = ReportRunner(FakeAnalyticsProvider(), mailer, FakeHistory(), FakeStorage())

    runner.run([make_client("Padaria", "111", "joao@padaria.com")], NOVEMBER)

    attachment = mailer.sent[0]["attachment"]
    assert attachment.filename == "relatorio-padaria-2026-11.pdf"
    assert attachment.content == FAKE_PDF


def test_stores_the_pdf_and_records_its_path():
    storage = FakeStorage()
    history = FakeHistory()
    runner = ReportRunner(FakeAnalyticsProvider(), SpyMailer(), history, storage)

    runner.run([make_client("Padaria", "111", "joao@padaria.com", client_id=1)], NOVEMBER)

    assert storage.saved == [("padaria/2026-11.pdf", FAKE_PDF)]
    assert history.pdf_paths == {1: "padaria/2026-11.pdf"}


def test_upload_failure_records_client_as_failed_and_sends_nothing():
    mailer = SpyMailer()
    history = FakeHistory()
    runner = ReportRunner(FakeAnalyticsProvider(), mailer, history, FakeStorage(fail=True))

    results = runner.run([make_client("Padaria", "111", "joao@padaria.com", client_id=1)], NOVEMBER)

    assert results[0].success is False
    assert "upload failed" in results[0].error
    assert history.records == [(1, "failed")]
    assert mailer.sent == []


def test_pdf_failure_records_client_as_failed_and_stores_nothing(monkeypatch):
    def broken_render_pdf(html):
        raise RuntimeError("pdf failed")

    monkeypatch.setattr("app.runner.render_pdf", broken_render_pdf)
    mailer = SpyMailer()
    storage = FakeStorage()
    history = FakeHistory()
    runner = ReportRunner(FakeAnalyticsProvider(), mailer, history, storage)

    results = runner.run([make_client("Padaria", "111", "joao@padaria.com", client_id=1)], NOVEMBER)

    assert results[0].success is False
    assert "pdf failed" in results[0].error
    assert history.records == [(1, "failed")]
    assert storage.saved == []
    assert mailer.sent == []
