import pytest
from fastapi.testclient import TestClient

from api.deps import get_session
from api.main import app


@pytest.fixture
def anon(session):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def test_health_needs_no_token(anon):
    assert anon.get("/health").status_code == 200


def test_missing_token_returns_401(anon):
    response = anon.get("/clients")

    assert response.status_code == 401
    assert response.json() == {"detail": "Não autenticado"}


def test_malformed_token_returns_401(anon):
    assert anon.get("/clients", headers=bearer("not-a-jwt")).status_code == 401


def test_token_signed_with_another_secret_returns_401(anon, make_token):
    token = make_token(secret="another-secret-with-at-least-32-characters")

    assert anon.get("/clients", headers=bearer(token)).status_code == 401


def test_expired_token_returns_401(anon, make_token):
    token = make_token(expires_in=-1)

    assert anon.get("/clients", headers=bearer(token)).status_code == 401


def test_email_not_allowed_returns_403(anon, make_token):
    token = make_token(email="intruso@gmail.com")
    response = anon.get("/clients", headers=bearer(token))

    assert response.status_code == 403
    assert response.json() == {"detail": "Acesso negado"}


def test_allowed_email_returns_200(anon, make_token):
    token = make_token(email="Equipe@Agencia.com")

    assert anon.get("/clients", headers=bearer(token)).status_code == 200