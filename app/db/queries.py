from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.models import Client, ReportRun, RunStatus

from app.db.models import Client

def list_active_clients(session: Session, slug: str | None = None) -> list[Client]:
    statement = select(Client).where(Client.active == True).order_by(Client.name)
    if slug:
        statement = statement.where(Client.slug == slug)
    return list(session.scalars(statement))

def get_report_run(session: Session, client_id: int, period_key: str) -> ReportRun | None:
    statement = select(ReportRun).where(ReportRun.client_id == client_id, ReportRun.period == period_key)
    return session.scalar(statement)


def was_report_sent(session: Session, client_id: int, period_key: str) -> bool:
    run = get_report_run(session, client_id, period_key)
    return run is not None and run.status == RunStatus.SENT




