from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db.models import Client, ReportRun, RunStatus


def list_active_clients(session: Session, slug: str | None = None) -> list[Client]:
    statement = select(Client).where(Client.active).order_by(Client.name)
    if slug:
        statement = statement.where(Client.slug == slug)
    return list(session.scalars(statement))


def get_report_run(session: Session, client_id: int, period_key: str) -> ReportRun | None:
    statement = select(ReportRun).where(ReportRun.client_id == client_id, ReportRun.period == period_key)
    return session.scalar(statement)


def was_report_sent(session: Session, client_id: int, period_key: str) -> bool:
    run = get_report_run(session, client_id, period_key)
    return run is not None and run.status == RunStatus.SENT


def save_report_run(
    session: Session,
    client_id: int,
    period_key: str,
    status: RunStatus,
    email_id: str | None = None,
    error: str | None = None,
    pdf_path: str | None = None,
) -> None:
    run = get_report_run(session, client_id, period_key)
    if run is None:
        run = ReportRun(client_id=client_id, period=period_key)
        session.add(run)

    now = datetime.now(timezone.utc)
    run.status = status
    run.email_id = email_id
    run.pdf_path = pdf_path
    run.error = error[:2000] if error else None
    run.attempted_at = now
    run.sent_at = now if status == RunStatus.SENT else None
    session.commit()

def list_clients(session: Session) -> list[Client]:
    statement = (
        select(Client)
        .options(selectinload(Client.recipients))
        .order_by(Client.name)
    )
    return list(session.scalars(statement))

def get_client(session: Session, client_id: int) -> Client | None:
    statement = (
        select(Client)
        .options(selectinload(Client.recipients))
        .where(Client.id == client_id)
    )
    return session.scalar(statement)