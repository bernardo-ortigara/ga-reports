from pathlib import Path

from app.mailer import Attachment


class FileMailer:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.count = 0

    def send(self, to: list[str], subject: str, html: str, attachment: Attachment | None = None) -> str:
        self.count += 1
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{self.count:02d}-{to[0]}.html"
        path.write_text(html, encoding="utf-8")
        print(f"[dry-run] {subject} → {path}")
        if attachment:
            # The PDF itself is written by LocalReportStorage.
            print(f"[dry-run] anexo: {attachment.filename}")
        return f"dry-run-{self.count}"


class NoHistory:
    def was_sent(self, client_id: int, period_key: str) -> bool:
        return False

    def record_sent(self, client_id: int, period_key: str, email_id: str, pdf_path: str | None = None) -> None:
        pass

    def record_failed(self, client_id: int, period_key: str, error: str) -> None:
        pass