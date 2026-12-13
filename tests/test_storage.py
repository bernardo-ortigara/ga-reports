from datetime import timedelta

import pytest

from app.db.models import Client
from app.reporting.periods import Period
from app.storage.base import ReportLinkSigner, ReportStorage
from app.storage.gcs import GCSReportLinkSigner, GCSReportStorage
from app.storage.local import LocalReportStorage

NOVEMBER = Period(2026, 11)
PADARIA = Client(id=1, name="Padaria", slug="padaria", ga_property_id="111")


class FakeBlob:
    def __init__(self):
        self.uploads = []
        self.signed = []

    def upload_from_string(self, data, content_type=None):
        self.uploads.append((data, content_type))

    def generate_signed_url(self, **kwargs):
        self.signed.append(kwargs)
        return "https://storage.example/signed"


class FakeCredentials:
    """Starts expired; refresh() gives it a token, as google-auth does."""

    def __init__(self, token=None):
        self.token = token
        self.refreshes = 0

    @property
    def valid(self):
        return self.token is not None

    def refresh(self, request):
        self.refreshes += 1
        self.token = f"token-{self.refreshes}"


class FakeBucket:
    def __init__(self):
        self.blobs = {}

    def blob(self, name):
        return self.blobs.setdefault(name, FakeBlob())


class FakeGCSClient:
    def __init__(self):
        self.buckets = {}

    def bucket(self, name):
        return self.buckets.setdefault(name, FakeBucket())


@pytest.mark.parametrize("storage_class", [LocalReportStorage, GCSReportStorage])
def test_storages_follow_the_contract(storage_class):
    assert issubclass(storage_class, ReportStorage)


def test_local_storage_writes_pdf_under_client_slug_and_month(tmp_path):
    path = LocalReportStorage(tmp_path).save(PADARIA, NOVEMBER, b"%PDF-1")

    assert path == "padaria/2026-11.pdf"
    assert (tmp_path / "padaria" / "2026-11.pdf").read_bytes() == b"%PDF-1"


def test_gcs_storage_uploads_pdf_to_the_bucket():
    gcs = FakeGCSClient()

    path = GCSReportStorage("relatorios", client=gcs).save(PADARIA, NOVEMBER, b"%PDF-1")

    assert path == "padaria/2026-11.pdf"
    blob = gcs.buckets["relatorios"].blobs["padaria/2026-11.pdf"]
    assert blob.uploads == [(b"%PDF-1", "application/pdf")]


def test_gcs_link_signer_follows_the_contract():
    assert issubclass(GCSReportLinkSigner, ReportLinkSigner)


def test_gcs_link_signer_signs_a_v4_get_url_for_the_service_account():
    gcs = FakeGCSClient()
    credentials = FakeCredentials()
    signer = GCSReportLinkSigner(
        "relatorios", "ga-reports@projeto.iam.gserviceaccount.com", client=gcs, credentials=credentials
    )

    url = signer.signed_url("padaria/2026-11.pdf", timedelta(minutes=5))

    assert url == "https://storage.example/signed"
    assert gcs.buckets["relatorios"].blobs["padaria/2026-11.pdf"].signed == [{
        "version": "v4",
        "method": "GET",
        "expiration": timedelta(minutes=5),
        "service_account_email": "ga-reports@projeto.iam.gserviceaccount.com",
        "access_token": "token-1",
    }]


def test_gcs_link_signer_refreshes_the_token_only_when_needed():
    credentials = FakeCredentials()
    signer = GCSReportLinkSigner("relatorios", "sa@x.iam", client=FakeGCSClient(), credentials=credentials)

    signer.signed_url("a.pdf", timedelta(minutes=5))
    signer.signed_url("b.pdf", timedelta(minutes=5))

    assert credentials.refreshes == 1

