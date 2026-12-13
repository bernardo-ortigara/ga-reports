import os
import time
from contextlib import contextmanager

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("WEB_ORIGIN", "http://localhost:3000")
os.environ.setdefault("API_JWT_SECRET", "test-secret-with-at-least-32-characters")
os.environ.setdefault("ALLOWED_EMAILS", "equipe@agencia.com")

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from api.deps import get_report_provider, get_session
from api.main import app
from app.analytics.fake import FakeAnalyticsProvider
from app.db.models import Base, Client, Recipient
from tests.fakes import FakeStorage, SpyMailer


@pytest.fixture
def session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([
            Client(
                id=1, name="Padaria Pão Quente", slug="padaria", ga_property_id="111",
                recipients=[Recipient(email="contato@padaria.com.br")],
            ),
            Client(id=2, name="Studio Pilates Leve", slug="pilates", ga_property_id="222", active=False),
        ])
        session.commit()
        yield session


@pytest.fixture
def make_token():
    def make(email="equipe@agencia.com", expires_in=300, secret=None):
        payload = {"email": email, "exp": int(time.time()) + expires_in}
        return jwt.encode(payload, secret or os.environ["API_JWT_SECRET"], algorithm="HS256")
    return make


@pytest.fixture
def api(session, make_token):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app, headers={"Authorization": f"Bearer {make_token()}"})
    app.dependency_overrides.clear()


@pytest.fixture
def count_queries(session):
    """`with count_queries() as queries:` records every SQL statement sent inside the block."""

    @contextmanager
    def record_queries():
        queries = []
        engine = session.get_bind()

        def record(conn, cursor, statement, parameters, context, executemany):
            queries.append(statement)

        event.listen(engine, "before_cursor_execute", record)
        try:
            yield queries
        finally:
            event.remove(engine, "before_cursor_execute", record)

    return record_queries



class Sending:
    """The fakes behind the API's sending pieces, for tests to inspect or break."""

    def __init__(self):
        self.mailer = SpyMailer()
        self.storage = FakeStorage()
        self.pdfs = []


@pytest.fixture
def sending(monkeypatch, api):
    """Replaces Google and Resend with fakes. The real wiring (app.wiring and
    api.deps) still runs, so the API's history and checks are the real ones."""
    fakes = Sending()

    def fake_render_pdf(html):
        fakes.pdfs.append(html)
        return b"%PDF-fake"

    monkeypatch.setattr("app.wiring.build_mailer", lambda: fakes.mailer)
    monkeypatch.setattr("app.wiring.GCSReportStorage", lambda bucket: fakes.storage)
    monkeypatch.setattr("app.wiring.get_provider", FakeAnalyticsProvider)
    monkeypatch.setattr("app.runner.render_pdf", fake_render_pdf)
    monkeypatch.setenv("REPORTS_BUCKET", "relatorios-teste")
    app.dependency_overrides[get_report_provider] = FakeAnalyticsProvider
    return fakes
