from abc import ABC, abstractmethod
from datetime import timedelta

from app.db.models import Client
from app.reporting.periods import Period


def report_pdf_path(client: Client, period: Period) -> str:
    return f"{client.slug}/{period.key}.pdf"


class ReportStorage(ABC):
    @abstractmethod
    def save(self, client: Client, period: Period, pdf: bytes) -> str:
        """Stores the report PDF and returns its path, like `padaria/2026-11.pdf`."""


class ReportLinkSigner(ABC):
    @abstractmethod
    def signed_url(self, path: str, expires: timedelta) -> str:
        """A temporary, read-only (GET) link to a stored PDF, like `padaria/2026-11.pdf`."""
