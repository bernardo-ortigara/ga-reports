from datetime import datetime, timezone

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session, selectinload

from app.db.models import Client, Recipient, ReportRun, RunStatus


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


def get_client_by_slug(session: Session, slug: str) -> Client | None:
    return session.scalar(select(Client).where(Client.slug == slug))


def create_client(
    session: Session, name: str, slug: str, ga_property_id: str, emails: list[str]
) -> Client:
    client = Client(
        name=name,
        slug=slug,
        ga_property_id=ga_property_id,
        recipients=[Recipient(email=email) for email in emails],
    )
    session.add(client)
    session.commit()
    return client


def update_client(
    session: Session,
    client: Client,
    name: str | None = None,
    ga_property_id: str | None = None,
    active: bool | None = None,
    emails: list[str] | None = None,
) -> Client:
    """Change the given fields; the slug never changes.

    `emails` replaces the recipient list. Rows whose email stays (ignoring
    case) are kept, so removing and re-adding an email in one save does not
    hit the unique (client_id, email) constraint.
    """
    if name is not None:
        client.name = name
    if ga_property_id is not None:
        client.ga_property_id = ga_property_id
    if active is not None:
        client.active = active
    if emails is not None:
        current = {recipient.email.lower(): recipient for recipient in client.recipients}
        recipients = []
        for email in emails:
            recipient = current.get(email.lower()) or Recipient()
            recipient.email = email
            recipients.append(recipient)
        client.recipients = recipients
    session.commit()
    return client


def get_last_runs(session: Session, client_ids: list[int]) -> dict[int, ReportRun]:
    """Return each client's report run with the highest period, any status.

    One query for any number of clients. Clients with no runs are left out.
    """
    if not client_ids:
        return {}
    latest = (
        select(ReportRun.client_id, func.max(ReportRun.period).label("period"))
        .where(ReportRun.client_id.in_(client_ids))
        .group_by(ReportRun.client_id)
        .subquery()
    )
    statement = select(ReportRun).join(
        latest,
        and_(ReportRun.client_id == latest.c.client_id, ReportRun.period == latest.c.period),
    )
    return {run.client_id: run for run in session.scalars(statement)}
