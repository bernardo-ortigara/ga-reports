import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.history import ReportHistory, ResendHistory
from app.db.models import Base, Client, RunStatus
from app.db.queries import get_report_run


@pytest.fixture
def session():
    # In-memory SQLite: no database server needed.
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Client(id=1, name="Padaria", slug="padaria", ga_property_id="111"))
        session.commit()
        yield session


def test_record_sent_saves_pdf_path(session):
    ReportHistory(session).record_sent(1, "2026-11", "email-1", pdf_path="padaria/2026-11.pdf")

    run = get_report_run(session, 1, "2026-11")
    assert run.status == RunStatus.SENT
    assert run.email_id == "email-1"
    assert run.pdf_path == "padaria/2026-11.pdf"


def test_record_failed_clears_pdf_path(session):
    history = ReportHistory(session)
    history.record_sent(1, "2026-11", "email-1", pdf_path="padaria/2026-11.pdf")

    history.record_failed(1, "2026-11", "UploadError: boom")

    run = get_report_run(session, 1, "2026-11")
    assert run.status == RunStatus.FAILED
    assert run.pdf_path is None


def test_resend_failure_keeps_a_sent_month(session):
    ReportHistory(session).record_sent(1, "2026-11", "email-1", pdf_path="padaria/2026-11.pdf")
    before = get_report_run(session, 1, "2026-11")
    sent_at, attempted_at = before.sent_at, before.attempted_at

    ResendHistory(session).record_failed(1, "2026-11", "RuntimeError: email refused")

    run = get_report_run(session, 1, "2026-11")
    assert run.status == RunStatus.SENT
    assert run.sent_at == sent_at
    assert run.attempted_at == attempted_at
    assert run.pdf_path == "padaria/2026-11.pdf"
    assert run.email_id == "email-1"
    assert run.error is None


def test_resend_failure_is_recorded_when_there_was_no_run(session):
    ResendHistory(session).record_failed(1, "2026-11", "RuntimeError: email refused")

    run = get_report_run(session, 1, "2026-11")
    assert run.status == RunStatus.FAILED
    assert run.error == "RuntimeError: email refused"


def test_resend_failure_replaces_a_failed_run(session):
    history = ResendHistory(session)
    history.record_failed(1, "2026-11", "RuntimeError: first")

    history.record_failed(1, "2026-11", "RuntimeError: second")

    run = get_report_run(session, 1, "2026-11")
    assert run.status == RunStatus.FAILED
    assert run.error == "RuntimeError: second"


def test_resend_success_records_a_sent_run(session):
    ResendHistory(session).record_sent(1, "2026-11", "email-2", pdf_path="padaria/2026-11.pdf")

    assert get_report_run(session, 1, "2026-11").status == RunStatus.SENT
