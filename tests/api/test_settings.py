from fastapi.testclient import TestClient

from api.main import app

SERVICE_ACCOUNT = "ga-reports@agencia-projeto.iam.gserviceaccount.com"


def test_settings_returns_the_service_account_email(api, monkeypatch):
    monkeypatch.setenv("SIGNER_SERVICE_ACCOUNT", SERVICE_ACCOUNT)

    response = api.get("/settings")

    assert response.status_code == 200
    assert response.json() == {"service_account_email": SERVICE_ACCOUNT}


def test_settings_without_token_returns_401(monkeypatch):
    monkeypatch.setenv("SIGNER_SERVICE_ACCOUNT", SERVICE_ACCOUNT)

    response = TestClient(app).get("/settings")

    assert response.status_code == 401
