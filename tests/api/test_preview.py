from datetime import date

import pytest
from fastapi.testclient import TestClient

from api.main import app
from app.db.models import Client, ReportRun
from app.reporting.periods import Period

LAST_MONTH = Period.previous_month(date.today())
THIS_MONTH = Period(date.today().year, date.today().month)


def next_month(period: Period) -> Period:
    if period.month == 12:
        return Period(period.year + 1, 1)
    return Period(period.year, period.month + 1)


def preview(api, client_id=1, period=LAST_MONTH.key):
    return api.get(f"/clients/{client_id}/preview", params={"period": period})


def test_preview_returns_the_report_html_for_the_month(api, sending):
    response = preview(api, period="2026-09")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "Padaria Pão Quente" in response.text
    assert "setembro de 2026" in response.text


def test_preview_writes_nothing(api, sending, session):
    response = preview(api)

    assert response.status_code == 200
    assert sending.pdfs == []
    assert sending.storage.saved == []
    assert sending.mailer.sent == []
    assert session.query(ReportRun).count() == 0


def test_preview_works_for_an_inactive_client(api, sending):
    assert preview(api, client_id=2).status_code == 200


def test_preview_of_an_unknown_client_is_404(api, sending):
    response = preview(api, client_id=99)

    assert response.status_code == 404
    assert response.json() == {"detail": "Cliente não encontrado"}


@pytest.mark.parametrize("period", ["2026-13", "2026-00", "abc", "2026-1", ""])
def test_preview_with_a_bad_period_is_422(api, sending, period):
    assert preview(api, period=period).status_code == 422


@pytest.mark.parametrize("period", [THIS_MONTH.key, next_month(THIS_MONTH).key, "2999-01"])
def test_preview_of_a_month_not_ended_is_422(api, sending, period):
    response = preview(api, period=period)

    assert response.status_code == 422
    assert response.json()["detail"][0]["msg"] == "Escolha um mês que já terminou"


def test_preview_without_period_is_422(api, sending):
    assert api.get("/clients/1/preview").status_code == 422


def test_preview_when_analytics_fails_is_502_with_the_message(api, sending, session):
    session.add(Client(id=3, name="Loja", slug="loja", ga_property_id="000000000"))
    session.commit()

    response = preview(api, client_id=3)

    assert response.status_code == 502
    assert "FakeAnalyticsError" in response.json()["detail"]


def test_preview_requires_login():
    response = TestClient(app).get("/clients/1/preview", params={"period": LAST_MONTH.key})

    assert response.status_code == 401
