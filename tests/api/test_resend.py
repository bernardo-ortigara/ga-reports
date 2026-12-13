from datetime import date, datetime, timezone

import pytest
from fastapi.testclient import TestClient

from api.main import app
from app.db.models import Client, ReportRun, RunStatus
from app.db.queries import get_report_run
from app.reporting.periods import Period

LAST_MONTH = Period.previous_month(date.today())
THIS_MONTH = Period(date.today().year, date.today().month)
SENT_AT = datetime(2026, 11, 5, 11, 0, tzinfo=timezone.utc)


def resend(api, client_id=1, period=LAST_MONTH.key):
    return api.post(f"/clients/{client_id}/resend", json={"period": period})


def add_sent_run(session, period=LAST_MONTH.key):
    session.add(ReportRun(
        client_id=1, period=period, status=RunStatus.SENT, email_id="email-old",
        pdf_path=f"padaria/{period}.pdf", attempted_at=SENT_AT, sent_at=SENT_AT,
    ))
    session.commit()


def stored_run(session, period=LAST_MONTH.key) -> ReportRun:
    session.expire_all()
    return get_report_run(session, 1, period)


def test_resend_sends_to_the_recipients_and_records_a_sent_run(api, sending, session):
    response = resend(api)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "sent"
    assert body["period"] == LAST_MONTH.key
    assert body["client_name"] == "Padaria Pão Quente"
    assert body["has_pdf"] is True
    assert [email["to"] for email in sending.mailer.sent] == [["contato@padaria.com.br"]]
    assert sending.storage.saved == [(f"padaria/{LAST_MONTH.key}.pdf", b"%PDF-fake")]
    run = stored_run(session)
    assert run.id == body["id"]
    assert run.status == RunStatus.SENT
    assert run.sent_at is not None
    assert run.pdf_path == f"padaria/{LAST_MONTH.key}.pdf"


def test_resend_replaces_a_month_already_sent(api, sending, session):
    add_sent_run(session)

    response = resend(api)

    assert response.status_code == 200
    run = stored_run(session)
    assert run.email_id == "email-1"
    assert run.sent_at.replace(tzinfo=timezone.utc) > SENT_AT


def test_failed_resend_keeps_a_sent_month_intact(api, sending, session):
    add_sent_run(session)
    sending.mailer.fail = True

    response = resend(api)

    assert response.status_code == 502
    assert response.json() == {"detail": "RuntimeError: email refused"}
    run = stored_run(session)
    assert run.status == RunStatus.SENT
    assert run.sent_at.replace(tzinfo=timezone.utc) == SENT_AT
    assert run.pdf_path == f"padaria/{LAST_MONTH.key}.pdf"
    assert run.email_id == "email-old"
    assert run.error is None


def test_failed_resend_records_the_failure_when_there_was_no_run(api, sending, session):
    sending.storage.fail = True

    response = resend(api)

    assert response.status_code == 502
    assert response.json() == {"detail": "RuntimeError: upload failed"}
    assert sending.mailer.sent == []
    run = stored_run(session)
    assert run.status == RunStatus.FAILED
    assert run.error == "RuntimeError: upload failed"


def test_failed_resend_replaces_a_failed_run(api, sending, session):
    session.add(ReportRun(client_id=1, period=LAST_MONTH.key, status=RunStatus.FAILED, error="old"))
    session.commit()
    sending.mailer.fail = True

    assert resend(api).status_code == 502
    assert stored_run(session).error == "RuntimeError: email refused"


def test_resend_to_an_inactive_client_is_409(api, sending, session):
    response = resend(api, client_id=2)

    assert response.status_code == 409
    assert response.json() == {"detail": "Cliente inativo"}
    assert sending.mailer.sent == []
    assert session.query(ReportRun).count() == 0


def test_resend_to_a_client_without_recipients_is_409(api, sending, session):
    session.add(Client(id=3, name="Loja", slug="loja", ga_property_id="333"))
    session.commit()

    response = resend(api, client_id=3)

    assert response.status_code == 409
    assert response.json() == {"detail": "Cliente sem destinatários"}
    assert session.query(ReportRun).count() == 0


def test_resend_to_an_unknown_client_is_404(api, sending):
    assert resend(api, client_id=99).status_code == 404


@pytest.mark.parametrize("period", ["2026-13", "abc", "", THIS_MONTH.key, "2999-01"])
def test_resend_with_a_bad_period_is_422(api, sending, session, period):
    assert resend(api, period=period).status_code == 422
    assert sending.mailer.sent == []
    assert session.query(ReportRun).count() == 0


def test_resend_rejects_extra_fields(api, sending):
    response = api.post("/clients/1/resend", json={"period": LAST_MONTH.key, "to": ["x@y.com"]})

    assert response.status_code == 422


def test_resend_requires_login():
    response = TestClient(app).post("/clients/1/resend", json={"period": LAST_MONTH.key})

    assert response.status_code == 401
