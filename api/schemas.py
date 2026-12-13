from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.db.models import Client, ReportRun, RunStatus


class RecipientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str


class LastRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    period: str
    status: RunStatus
    attempted_at: datetime
    sent_at: datetime | None


class ClientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    ga_property_id: str
    active: bool
    recipients: list[RecipientOut]
    last_run: LastRunOut | None = None

    @classmethod
    def from_client(cls, client: Client, last_run: ReportRun | None) -> "ClientOut":
        out = cls.model_validate(client)
        out.last_run = LastRunOut.model_validate(last_run) if last_run else None
        return out
