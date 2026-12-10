import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.history import ReportHistory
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
