from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from api.deps import get_link_signer, get_session
from api.main import app
from app.db.models import Client, ReportRun, RunStatus
from app.storage.base import ReportLinkSigner

SIGNED_URL = "https://signed.example/report?X-Goog-Signature=abc"


class FakeLinkSigner(ReportLinkSigner):
    """Records what it was asked to sign; never calls Google."""

    def __init__(self):
        self.calls = []

    def signed_url(self, path, expires):
        self.calls.append((path, expires))
        return SIGNED_URL


@pytest.fixture
def signer():
    fake = FakeLinkSigner()
    app.dependency_overrides[get_link_signer] = lambda: fake
    yield fake


def add_run(session, client_id, period, status=RunStatus.SENT, minute=0, error=None):
    attempted = datetime(int(period[:4]), int(period[5:]), 5, 11, minute, tzinfo=timezone.utc)
    sent = status == RunStatus.SENT
    run = ReportRun(
        client_id=client_id,
        period=period,
        status=status,
        error=error,
        pdf_path=f"cliente-{client_id}/{period}.pdf" if sent else None,
        attempted_at=attempted,
        sent_at=attempted if sent else None,
    )
    session.add(run)
    session.commit()
    return run


@pytest.fixture
def ten_runs(session):
    """Five months (2026-07 to 2026-11) for Padaria (11:00) and Clínica (11:01).

    Clínica failed in October and November.
    """
    session.add(Client(id=3, name="Clínica Sorriso", slug="clinica", ga_property_id="333"))
    session.commit()
    for month in range(7, 12):
        period = f"2026-{month:02d}"
        add_run(session, 1, period)
        if month >= 10:
            add_run(session, 3, period, RunStatus.FAILED, minute=1, error="Sem permissão no GA")
        else:
            add_run(session, 3, period, minute=1)


def keys(body):
    return [(item["period"], item["client_id"]) for item in body["items"]]


# GET /runs

def test_runs_are_newest_first_by_period_then_attempted_at(api, ten_runs):
    body = api.get("/runs").json()

    assert keys(body)[:4] == [("2026-11", 3), ("2026-11", 1), ("2026-10", 3), ("2026-10", 1)]


def test_run_item_fields(api, ten_runs):
    sent, failed = api.get("/runs", params={"period": "2026-11"}).json()["items"][::-1]

    assert set(sent) == {
        "id", "period", "status", "client_id", "client_name",
        "attempted_at", "sent_at", "error", "has_pdf",
    }
    assert sent["client_name"] == "Padaria Pão Quente"
    assert sent["status"] == "sent"
    assert sent["sent_at"].startswith("2026-11-05T11:00:00")
    assert sent["has_pdf"] is True
    assert sent["error"] is None
    assert failed["client_name"] == "Clínica Sorriso"
    assert failed["status"] == "failed"
    assert failed["sent_at"] is None
    assert failed["has_pdf"] is False
    assert failed["error"] == "Sem permissão no GA"


def test_filter_by_client(api, ten_runs):
    body = api.get("/runs", params={"client_id": 3}).json()

    assert body["total"] == 5
    assert {item["client_id"] for item in body["items"]} == {3}


def test_filter_by_period(api, ten_runs):
    body = api.get("/runs", params={"period": "2026-09"}).json()

    assert body["total"] == 2
    assert keys(body) == [("2026-09", 3), ("2026-09", 1)]


def test_filter_by_status(api, ten_runs):
    body = api.get("/runs", params={"status": "failed"}).json()

    assert body["total"] == 2
    assert keys(body) == [("2026-11", 3), ("2026-10", 3)]


def test_filters_combine(api, ten_runs):
    body = api.get("/runs", params={"client_id": 3, "period": "2026-09", "status": "failed"}).json()

    assert body == {"items": [], "total": 0}


def test_paging_has_8_per_page_and_the_total(api, ten_runs):
    first = api.get("/runs").json()
    second = api.get("/runs", params={"page": 2}).json()

    assert len(first["items"]) == 8
    assert first["total"] == 10
    assert keys(second) == [("2026-07", 3), ("2026-07", 1)]
    assert second["total"] == 10


def test_page_past_the_end_is_empty_with_the_total(api, ten_runs):
    assert api.get("/runs", params={"page": 3}).json() == {"items": [], "total": 10}


def test_total_follows_the_filters(api, ten_runs):
    body = api.get("/runs", params={"client_id": 1, "page": 1}).json()

    assert len(body["items"]) == 5
    assert body["total"] == 5


@pytest.mark.parametrize(
    "params",
    [{"period": "2026-13"}, {"period": "nov-2026"}, {"status": "lost"}, {"page": 0}, {"client_id": "x"}],
)
def test_invalid_filters_return_422(api, params):
    assert api.get("/runs", params=params).status_code == 422


def test_runs_use_two_queries(api, ten_runs, count_queries):
    with count_queries() as queries:
        api.get("/runs")

    assert len(queries) == 2


# GET /runs/periods

def test_periods_are_the_distinct_periods_newest_first(api, ten_runs):
    response = api.get("/runs/periods")

    assert response.status_code == 200
    assert response.json() == ["2026-11", "2026-10", "2026-09", "2026-08", "2026-07"]


def test_periods_are_empty_without_runs(api):
    assert api.get("/runs/periods").json() == []


# GET /runs/{id}/pdf

def test_pdf_returns_a_signed_url_valid_for_5_minutes(api, session, signer):
    run = add_run(session, 1, "2026-11")

    response = api.get(f"/runs/{run.id}/pdf")

    assert response.status_code == 200
    assert response.json() == {"url": SIGNED_URL}
    assert signer.calls == [("cliente-1/2026-11.pdf", timedelta(minutes=5))]


def test_pdf_of_a_run_without_pdf_returns_404(api, session, signer):
    run = add_run(session, 1, "2026-11", RunStatus.FAILED, error="Falhou")

    response = api.get(f"/runs/{run.id}/pdf")

    assert response.status_code == 404
    assert response.json() == {"detail": "PDF não disponível"}
    assert signer.calls == []


def test_pdf_of_an_unknown_run_returns_404(api, signer):
    response = api.get("/runs/999/pdf")

    assert response.status_code == 404
    assert response.json() == {"detail": "Envio não encontrado"}
    assert signer.calls == []


# Never expose where the PDF is stored

def test_no_answer_carries_the_pdf_path(api, session, ten_runs, signer):
    run_id = api.get("/runs").json()["items"][1]["id"]
    answers = [
        api.get("/runs").text,
        api.get("/runs", params={"page": 2}).text,
        api.get("/runs/periods").text,
        api.get(f"/runs/{run_id}/pdf").text,
    ]

    for text in answers:
        assert "pdf_path" not in text
        assert ".pdf" not in text


# Login

@pytest.fixture
def anon(session):
    app.dependency_overrides[get_session] = lambda: session
    app.dependency_overrides[get_link_signer] = FakeLinkSigner
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.mark.parametrize("path", ["/runs", "/runs/periods", "/runs/1/pdf"])
def test_runs_endpoints_require_login(anon, path):
    assert anon.get(path).status_code == 401
