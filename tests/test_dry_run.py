from app.dry_run import FileMailer, NoHistory
from app.mailer import Attachment


def test_file_mailer_saves_html_to_file(tmp_path):
    mailer = FileMailer(tmp_path)

    mailer.send(to=["joao@padaria.com"], subject="Relatório", html="<p>Oi</p>")

    saved = tmp_path / "01-joao@padaria.com.html"
    assert saved.read_text(encoding="utf-8") == "<p>Oi</p>"


def test_no_history_never_reports_sent():
    assert NoHistory().was_sent(1, "2026-11") is False

def test_file_mailer_accepts_an_attachment_without_writing_it(tmp_path):
    mailer = FileMailer(tmp_path)
    pdf = Attachment(filename="relatorio-padaria-2026-11.pdf", content=b"%PDF-1")

    mailer.send(to=["joao@padaria.com"], subject="Relatório", html="<p>Oi</p>", attachment=pdf)

    assert [p.name for p in tmp_path.iterdir()] == ["01-joao@padaria.com.html"]
