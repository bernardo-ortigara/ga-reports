from unittest.mock import patch

from app.mailer import Attachment, Mailer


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

def test_sends_pdf_attachment_with_its_filename():
    mailer = Mailer(api_key="re_test", sender="relatorios@agencia.com")
    pdf = Attachment(filename="relatorio-padaria-2026-11.pdf", content=b"%PDF-1")

    with patch("resend.Emails.send", return_value={"id": "abc"}) as fake_send:
        mailer.send(to=["joao@padaria.com"], subject="Relatório", html="<p>Oi</p>", attachment=pdf)

    params = fake_send.call_args.args[0]
    assert params["attachments"] == [{"filename": "relatorio-padaria-2026-11.pdf", "content": list(b"%PDF-1")}]


def test_without_attachment_sends_no_attachments():
    mailer = Mailer(api_key="re_test", sender="relatorios@agencia.com")

    with patch("resend.Emails.send", return_value={"id": "abc"}) as fake_send:
        mailer.send(to=["joao@padaria.com"], subject="Relatório", html="<p>Oi</p>")

    assert "attachments" not in fake_send.call_args.args[0]
