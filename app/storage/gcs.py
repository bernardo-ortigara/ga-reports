from google.cloud import storage

from app.db.models import Client
from app.reporting.periods import Period
from app.storage.base import ReportStorage, report_pdf_path


class GCSReportStorage(ReportStorage):
    def __init__(self, bucket_name: str, client: storage.Client | None = None):
        # Without a client, it uses the job's service account (Application Default Credentials).
        self.bucket = (client or storage.Client()).bucket(bucket_name)

    def save(self, client: Client, period: Period, pdf: bytes) -> str:
        path = report_pdf_path(client, period)
        self.bucket.blob(path).upload_from_string(pdf, content_type="application/pdf")
        return path
