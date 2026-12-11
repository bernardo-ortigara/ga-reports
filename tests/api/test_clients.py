def test_health(api):
    response = api.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_clients_includes_inactive_and_recipients(api):
    response = api.get("/clients")

    assert response.status_code == 200
    body = response.json()
    assert [c["name"] for c in body] == ["Padaria Pão Quente", "Studio Pilates Leve"]
    assert body[0]["recipients"] == [{"id": 1, "email": "contato@padaria.com.br"}]
    assert body[1]["active"] is False


def test_get_client(api):
    response = api.get("/clients/1")

    assert response.status_code == 200
    assert response.json()["slug"] == "padaria"


def test_get_unknown_client_returns_404(api):
    response = api.get("/clients/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Cliente não encontrado"}