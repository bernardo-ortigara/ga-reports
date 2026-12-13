from collections.abc import Iterator
from functools import cache
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.analytics.base import AnalyticsProvider
from app.analytics.factory import get_provider
from app.config import get_env
from app.db.database import SessionLocal
from app.db.history import ResendHistory
from app.runner import ReportRunner
from app.storage.base import ReportLinkSigner
from app.storage.gcs import GCSReportLinkSigner
from app.wiring import build_report_runner

API_JWT_SECRET = get_env("API_JWT_SECRET")
ALLOWED_EMAILS = {
    email.strip().lower() for email in get_env("ALLOWED_EMAILS").split(",") if email.strip()
}

bearer = HTTPBearer(auto_error=False)

def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session

def require_user(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],) -> str:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Não autenticado")

    try:
        payload = jwt.decode(
            credentials.credentials,
            API_JWT_SECRET,
            algorithms=["HS256"],
            options={"require": ["exp", "email"]},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Não autenticado")

    email = str(payload["email"]).strip().lower()
    if email not in ALLOWED_EMAILS:
        raise HTTPException(status_code=403, detail="Acesso negado")
    return email


@cache
def get_link_signer() -> ReportLinkSigner:
    """Built on first use, so the API starts (and tests run) without the bucket settings."""
    return GCSReportLinkSigner(get_env("REPORTS_BUCKET"), get_env("SIGNER_SERVICE_ACCOUNT"))


def get_report_provider() -> AnalyticsProvider:
    return get_provider()


def get_report_runner(session: Annotated[Session, Depends(get_session)]) -> ReportRunner:
    """The job's real sending pieces (EMAIL_OVERRIDE rule included).

    ResendHistory: a failed resend never erases a month that was already sent.
    """
    return build_report_runner(session, history=ResendHistory)
