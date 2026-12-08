from unittest.mock import patch

from app.mailer import Mailer


def test_override_redirects_and_keeps_original_recipients_in_subject():
    mailer = Mailer(api_key="re_test", sender="relatorios@agencia.com", override="eu@gmail.com")

    with patch("resend.Emails.send", return_value={"id": "abc"}) as fake_send:
        mailer.send(to=["joao@padaria.com"], subject="Relatório", html="<p>Oi</p>")

    params = fake_send.call_args.args[0]
    assert params["to"] == ["eu@gmail.com"]
    assert params["subject"] == "[TESTE para joao@padaria.com] Relatório"


def test_without_override_sends_to_original_recipients():
    mailer = Mailer(api_key="re_test", sender="relatorios@agencia.com")

    with patch("resend.Emails.send", return_value={"id": "abc"}) as fake_send:
        mailer.send(to=["joao@padaria.com"], subject="Relatório", html="<p>Oi</p>")

    params = fake_send.call_args.args[0]
    assert params["to"] == ["joao@padaria.com"]
    assert params["subject"] == "Relatório"