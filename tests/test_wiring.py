import os

os.environ.setdefault("DATABASE_URL", "sqlite://")

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import app.main
from app.db.history import ReportHistory
from app.db.models import Base
from app.wiring import build_mailer, build_report_runner

OVERRIDE_REQUIRED = "EMAIL_OVERRIDE"


class MailerSpy:
    """Stands in for the Resend Mailer: records how it was built, sends nothing."""

    created = []

    def __init__(self, api_key, sender, override=None):
        self.override = override
        MailerSpy.created.append(self)


@pytest.fixture
def env(monkeypatch):
    MailerSpy.created = []
    monkeypatch.setattr("app.wiring.Mailer", MailerSpy)
    monkeypatch.setenv("RESEND_API_KEY", "re_test")
    monkeypatch.setenv("EMAIL_FROM", "relatorios@agencia.com")
    monkeypatch.delenv("EMAIL_OVERRIDE", raising=False)
    return monkeypatch


def test_mailer_is_refused_outside_production_without_override(env):
    env.setenv("ENVIRONMENT", "development")

    with pytest.raises(RuntimeError, match=OVERRIDE_REQUIRED):
        build_mailer()
    assert MailerSpy.created == []


def test_mailer_uses_the_override_outside_production(env):
    env.setenv("ENVIRONMENT", "development")
    env.setenv("EMAIL_OVERRIDE", "teste@agencia.com")

    assert build_mailer().override == "teste@agencia.com"


def test_mailer_needs_no_override_in_production(env):
    env.setenv("ENVIRONMENT", "production")

    assert build_mailer().override is None


def test_runner_is_refused_before_building_other_pieces(env):
    env.setenv("ENVIRONMENT", "development")

    def no_storage(bucket):
        raise AssertionError("storage built before the EMAIL_OVERRIDE check")

    env.setattr("app.wiring.GCSReportStorage", no_storage)

    with pytest.raises(RuntimeError, match=OVERRIDE_REQUIRED):
        build_report_runner(session=None)


def test_runner_gets_the_given_history_over_the_session(env):
    env.setenv("ENVIRONMENT", "production")
    env.setenv("ANALYTICS_BACKEND", "fake")
    env.setenv("REPORTS_BUCKET", "relatorios")
    env.setattr("app.wiring.GCSReportStorage", lambda bucket: f"storage:{bucket}")

    class OtherHistory(ReportHistory):
        pass

    runner = build_report_runner(session="session", history=OtherHistory)

    assert isinstance(runner.history, OtherHistory)
    assert runner.history.session == "session"
    assert runner.storage == "storage:relatorios"


def test_job_refuses_to_send_outside_production_without_override(env):
    env.setenv("ENVIRONMENT", "development")
    env.setattr("sys.argv", ["app.main", "--month", "2026-11"])
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    env.setattr("app.main.SessionLocal", sessionmaker(bind=engine))

    def no_send(params):
        raise AssertionError("an email was sent")

    env.setattr("app.mailer.resend.Emails.send", no_send)

    with pytest.raises(RuntimeError, match=OVERRIDE_REQUIRED):
        app.main.main()
    assert MailerSpy.created == []
