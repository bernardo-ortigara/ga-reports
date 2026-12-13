from datetime import timedelta

import google.auth
from google.auth.credentials import Credentials
from google.auth.transport.requests import Request
from google.cloud import storage

from app.db.models import Client
from app.reporting.periods import Period
from app.storage.base import ReportLinkSigner, ReportStorage, report_pdf_path

CLOUD_PLATFORM_SCOPE = "https://www.googleapis.com/auth/cloud-platform"


class GCSReportStorage(ReportStorage):
    def __init__(self, bucket_name: str, client: storage.Client | None = None):
        # Without a client, it uses the job's service account (Application Default Credentials).
        self.bucket = (client or storage.Client()).bucket(bucket_name)

    def save(self, client: Client, period: Period, pdf: bytes) -> str:
        path = report_pdf_path(client, period)
        self.bucket.blob(path).upload_from_string(pdf, content_type="application/pdf")
        return path


class GCSReportLinkSigner(ReportLinkSigner):
    """Signs V4 URLs without a key file.

    Google signs for `service_account_email` (IAM signBlob), authorized by the
    access token of the Application Default Credentials.
    """

    def __init__(
        self,
        bucket_name: str,
        service_account_email: str,
        client: storage.Client | None = None,
        credentials: Credentials | None = None,
    ):
        project = None
        if credentials is None:
            credentials, project = google.auth.default(scopes=[CLOUD_PLATFORM_SCOPE])
        self.credentials = credentials
        self.service_account_email = service_account_email
        client = client or storage.Client(project=project, credentials=credentials)
        self.bucket = client.bucket(bucket_name)

    def signed_url(self, path: str, expires: timedelta) -> str:
        if not self.credentials.valid:
            self.credentials.refresh(Request())
        return self.bucket.blob(path).generate_signed_url(
            version="v4",
            method="GET",
            expiration=expires,
            service_account_email=self.service_account_email,
            access_token=self.credentials.token,
        )
