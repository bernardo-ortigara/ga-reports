import pytest
from fastapi.testclient import TestClient

from api.deps import get_session
from api.main import app
from app.db.models import ReportRun, RunStatus

NEW_CLIENT = {
    "name": "  Clínica Sorriso  ",
    "slug": "clinica-sorriso",
    "ga_property_id": "412345678",
    "recipients": ["contato@sorriso.com.br", "financeiro@sorriso.com.br"],
}


def field_errors(response):
    """{"name": "message", ...} from FastAPI's 422 body."""
    return {error["loc"][1]: error["msg"] for error in response.json()["detail"]}


def emails(body):
    return sorted(recipient["email"] for recipient in body["recipients"])


# POST /clients

def test_create_client_returns_201_with_the_client(api):
    response = api.post("/clients", json=NEW_CLIENT)

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Clínica Sorriso"
    assert body["slug"] == "clinica-sorriso"
    assert body["ga_property_id"] == "412345678"
    assert body["active"] is True
    assert body["last_run"] is None
    assert emails(body) == ["contato@sorriso.com.br", "financeiro@sorriso.com.br"]
    assert api.get(f"/clients/{body['id']}").json() == body


def test_create_client_with_existing_slug_returns_409(api):
    response = api.post("/clients", json={**NEW_CLIENT, "slug": "padaria"})

    assert response.status_code == 409
    assert response.json() == {"detail": "Já existe um cliente com este slug"}


def test_create_client_merges_duplicate_emails_ignoring_case(api):
    recipients = ["Contato@Sorriso.com.br", "contato@sorriso.com.br", " contato@sorriso.com.br "]
    response = api.post("/clients", json={**NEW_CLIENT, "recipients": recipients})

    assert response.status_code == 201
    assert emails(response.json()) == ["Contato@Sorriso.com.br"]


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("name", "   ", "Informe o nome"),
        ("name", "x" * 201, "Use no máximo 200 caracteres"),
        ("slug", "Clinica Sorriso", "Use letras minúsculas, números e hífens (ex.: padaria-pao-quente)"),
        ("slug", "clinica--sorriso", "Use letras minúsculas, números e hífens (ex.: padaria-pao-quente)"),
        ("slug", "-clinica", "Use letras minúsculas, números e hífens (ex.: padaria-pao-quente)"),
        ("slug", "a" * 101, "Use no máximo 100 caracteres"),
        ("ga_property_id", "G-12345", "Use só números"),
        ("ga_property_id", "1" * 33, "Use no máximo 32 dígitos"),
        ("recipients", [], "Adicione pelo menos um email"),
        ("recipients", ["contato@sorriso"], "Email inválido: contato@sorriso"),
        ("recipients", ["contato.sorriso.com.br"], "Email inválido: contato.sorriso.com.br"),
    ],
)
def test_create_client_validation_errors_are_per_field(api, field, value, message):
    response = api.post("/clients", json={**NEW_CLIENT, field: value})

    assert response.status_code == 422
    assert field_errors(response) == {field: message}


def test_create_client_saves_nothing_when_invalid(api):
    api.post("/clients", json={**NEW_CLIENT, "recipients": ["invalido"]})

    assert len(api.get("/clients").json()) == 2


# PATCH /clients/{id}

def test_patch_updates_name_and_property_id(api):
    response = api.patch("/clients/1", json={"name": " Padaria Nova ", "ga_property_id": "999"})

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Padaria Nova"
    assert body["ga_property_id"] == "999"
    assert emails(body) == ["contato@padaria.com.br"]


def test_patch_replaces_recipients(api):
    response = api.patch(
        "/clients/1", json={"recipients": ["novo@padaria.com.br", "outro@padaria.com.br"]}
    )

    assert response.status_code == 200
    assert emails(response.json()) == ["novo@padaria.com.br", "outro@padaria.com.br"]
    assert emails(api.get("/clients/1").json()) == ["novo@padaria.com.br", "outro@padaria.com.br"]


def test_patch_keeps_recipients_that_stay(api):
    before = api.get("/clients/1").json()["recipients"][0]

    response = api.patch(
        "/clients/1", json={"recipients": ["CONTATO@padaria.com.br", "novo@padaria.com.br"]}
    )

    after = {r["email"]: r["id"] for r in response.json()["recipients"]}
    assert after["CONTATO@padaria.com.br"] == before["id"]
    assert "contato@padaria.com.br" not in after


def test_patch_rejects_an_empty_recipient_list(api):
    response = api.patch("/clients/1", json={"recipients": []})

    assert response.status_code == 422
    assert field_errors(response) == {"recipients": "Adicione pelo menos um email"}


def test_patch_deactivates_and_reactivates(api):
    deactivated = api.patch("/clients/1", json={"active": False})
    assert deactivated.status_code == 200
    assert deactivated.json()["active"] is False
    assert emails(deactivated.json()) == ["contato@padaria.com.br"]

    reactivated = api.patch("/clients/1", json={"active": True})
    assert reactivated.status_code == 200
    assert reactivated.json()["active"] is True


def test_patch_cannot_change_the_slug(api):
    response = api.patch("/clients/1", json={"slug": "outro-slug"})

    assert response.status_code == 422
    assert api.get("/clients/1").json()["slug"] == "padaria"


def test_patch_returns_the_last_run(api, session):
    session.add(ReportRun(client_id=1, period="2026-11", status=RunStatus.SENT))
    session.commit()

    response = api.patch("/clients/1", json={"name": "Padaria Nova"})

    assert response.json()["last_run"]["period"] == "2026-11"


def test_patch_unknown_client_returns_404(api):
    response = api.patch("/clients/999", json={"active": False})

    assert response.status_code == 404
    assert response.json() == {"detail": "Cliente não encontrado"}


# Login

@pytest.fixture
def anon(session):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_create_and_update_require_login(anon):
    assert anon.post("/clients", json=NEW_CLIENT).status_code == 401
    assert anon.patch("/clients/1", json={"active": False}).status_code == 401
