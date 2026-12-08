from pathlib import Path


class FileMailer:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.count = 0

    def send(self, to: list[str], subject: str, html: str) -> str:
        self.count += 1
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{self.count:02d}-{to[0]}.html"
        path.write_text(html, encoding="utf-8")
        print(f"[dry-run] {subject} → {path}")
        return f"dry-run-{self.count}"


class NoHistory:
    def was_sent(self, client_id: int, period_key: str) -> bool:
        return False

    def record_sent(self, client_id: int, period_key: str, email_id: str) -> None:
        pass

    def record_failed(self, client_id: int, period_key: str, error: str) -> None:
        pass