from pathlib import Path

from app.db.models import Client
from app.reporting.periods import Period
from app.storage.base import ReportStorage, report_pdf_path


class LocalReportStorage(ReportStorage):
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir

    def save(self, client: Client, period: Period, pdf: bytes) -> str:
        path = report_pdf_path(client, period)
        file = self.output_dir / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(pdf)
        print(f"[dry-run] PDF → {file}")
        return path
