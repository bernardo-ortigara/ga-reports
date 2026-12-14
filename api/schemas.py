import re
from datetime import date, datetime
from typing import Annotated

from email_validator import EmailNotValidError, validate_email
from pydantic import AfterValidator, BaseModel, ConfigDict
from pydantic_core import PydanticCustomError

from app.db.models import Client, ReportRun, RunStatus
from app.reporting.periods import Period

SLUG_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
PERIOD_PATTERN = re.compile(r"\d{4}-(0[1-9]|1[0-2])")


# Validation messages are pt-BR: the web shows them under each field.

def _check_name(value: str) -> str:
    value = value.strip()
    if not value:
        raise PydanticCustomError("name_required", "Informe o nome")
    if len(value) > 200:
        raise PydanticCustomError("name_too_long", "Use no máximo 200 caracteres")
    return value


def _check_slug(value: str) -> str:
    value = value.strip()
    if not value:
        raise PydanticCustomError("slug_required", "Informe o slug")
    if len(value) > 100:
        raise PydanticCustomError("slug_too_long", "Use no máximo 100 caracteres")
    if not SLUG_PATTERN.fullmatch(value):
        raise PydanticCustomError(
            "slug_format", "Use letras minúsculas, números e hífens (ex.: padaria-pao-quente)"
        )
    return value


def _check_property_id(value: str) -> str:
    value = value.strip()
    if not value:
        raise PydanticCustomError("property_id_required", "Informe o ID da propriedade")
    if not value.isascii() or not value.isdigit():
        raise PydanticCustomError("property_id_format", "Use só números")
    if len(value) > 32:
        raise PydanticCustomError("property_id_too_long", "Use no máximo 32 dígitos")
    return value


def _check_recipients(values: list[str]) -> list[str]:
    """Validate each email and merge duplicates, ignoring case (the first spelling wins)."""
    emails: list[str] = []
    seen: set[str] = set()
    for value in values:
        email = value.strip()
        try:
            validate_email(email, check_deliverability=False)
        except EmailNotValidError:
            raise PydanticCustomError("email", "Email inválido: {email}", {"email": email})
        if email.lower() not in seen:
            seen.add(email.lower())
            emails.append(email)
    if not emails:
        raise PydanticCustomError("recipients_required", "Adicione pelo menos um email")
    return emails


def check_report_period(value: str) -> str:
    """A month that has already ended, as YYYY-MM: the last month or earlier."""
    if not PERIOD_PATTERN.fullmatch(value):
        raise PydanticCustomError("period_format", "Use o formato AAAA-MM (ex.: 2026-11)")
    if Period.parse(value).key > Period.previous_month(date.today()).key:
        raise PydanticCustomError("period_not_ended", "Escolha um mês que já terminou")
    return value


Name = Annotated[str, AfterValidator(_check_name)]
Slug = Annotated[str, AfterValidator(_check_slug)]
PropertyId = Annotated[str, AfterValidator(_check_property_id)]
Recipients = Annotated[list[str], AfterValidator(_check_recipients)]
ReportPeriod = Annotated[str, AfterValidator(check_report_period)]


class ClientIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Name
    slug: Slug
    ga_property_id: PropertyId
    recipients: Recipients


class ClientUpdate(BaseModel):
    """Every field is optional; the slug cannot be changed."""

    model_config = ConfigDict(extra="forbid")

    name: Name | None = None
    ga_property_id: PropertyId | None = None
    active: bool | None = None
    recipients: Recipients | None = None


class ResendIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    period: ReportPeriod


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


class RunOut(BaseModel):
    """One report run. Never carries the PDF's path or bucket: only `has_pdf`."""

    id: int
    period: str
    status: RunStatus
    client_id: int
    client_name: str
    attempted_at: datetime
    sent_at: datetime | None
    error: str | None
    has_pdf: bool

    @classmethod
    def from_run(cls, run: ReportRun, client_name: str) -> "RunOut":
        return cls(
            id=run.id,
            period=run.period,
            status=run.status,
            client_id=run.client_id,
            client_name=client_name,
            attempted_at=run.attempted_at,
            sent_at=run.sent_at,
            error=run.error,
            has_pdf=run.pdf_path is not None,
        )


class RunPage(BaseModel):
    items: list[RunOut]
    total: int


class PdfLink(BaseModel):
    url: str



class Settings(BaseModel):
    """Install settings the help page shows."""

    service_account_email: str
