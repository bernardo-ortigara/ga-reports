"""The real sending pieces, built in one place for the job and the API."""

from sqlalchemy.orm import Session

from app.analytics.factory import get_provider
from app.config import get_env, get_optional_env
from app.db.history import ReportHistory
from app.mailer import Mailer
from app.runner import ReportRunner
from app.storage.gcs import GCSReportStorage


def build_mailer() -> Mailer:
    """The Resend mailer. Outside production, EMAIL_OVERRIDE is required.

    Every email then goes to the override address, so a test run never
    reaches a real client.
    """
    override = get_optional_env("EMAIL_OVERRIDE")
    if get_env("ENVIRONMENT") != "production" and not override:
        raise RuntimeError(
            "Fora de produção, defina EMAIL_OVERRIDE no .env para não enviar emails a clientes reais."
        )
    return Mailer(api_key=get_env("RESEND_API_KEY"), sender=get_env("EMAIL_FROM"), override=override)


def build_report_runner(
    session: Session, history: type[ReportHistory] = ReportHistory
) -> ReportRunner:
    """A runner that really sends: Resend, the reports bucket and `history` over `session`.

    The mailer is built first, so a missing EMAIL_OVERRIDE stops everything
    before any other piece is created.
    """
    mailer = build_mailer()
    return ReportRunner(
        provider=get_provider(),
        mailer=mailer,
        history=history(session),
        storage=GCSReportStorage(get_env("REPORTS_BUCKET")),
    )
