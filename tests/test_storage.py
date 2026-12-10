import pytest

from app.db.models import Client
from app.reporting.periods import Period
from app.storage.base import ReportStorage
from app.storage.gcs import GCSReportStorage
from app.storage.local import LocalReportStorage

NOVEMBER = Period(2026, 11)
PADARIA = Client(id=1, name="Padaria", slug="padaria", ga_property_id="111")


class FakeBlob:
    def __init__(self):
        self.uploads = []

    def upload_from_string(self, data, content_type=None):
        self.uploads.append((data, content_type))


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
