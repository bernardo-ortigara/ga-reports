from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Client

def list_active_clients(session: Session) -> list[Client]:
    statement = select(Client).where(Client.active == True).order_by(Client.name)
    return list(session.scalars(statement))


