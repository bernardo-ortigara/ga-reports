from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api.deps import get_link_signer, get_report_provider, get_report_runner, get_session, require_user
from api.schemas import (
    ClientIn,
    ClientOut,
    ClientUpdate,
    PdfLink,
    ReportPeriod,
    ResendIn,
    RunOut,
    RunPage,
    Settings,
)
from app.analytics.base import AnalyticsProvider
from app.db.queries import (
    create_client,
    get_client,
    get_client_by_slug,
    get_last_runs,
    get_report_run,
    get_run,
    list_clients,
    list_run_periods,
    list_runs,
    update_client,
)
from app.db.models import RunStatus
from app.reporting.periods import Period
from app.reporting.report import build_context, render_report
from app.runner import ReportRunner
from app.storage.base import ReportLinkSigner

from fastapi.middleware.cors import CORSMiddleware

from app.config import get_env


app = FastAPI(title="GA Reports API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[get_env("WEB_ORIGIN")],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

SessionDep = Annotated[Session, Depends(get_session)]
CLIENT_NOT_FOUND = "Cliente não encontrado"
SLUG_TAKEN = "Já existe um cliente com este slug"
RUN_NOT_FOUND = "Envio não encontrado"
PDF_NOT_FOUND = "PDF não disponível"
RUNS_PER_PAGE = 8
PDF_LINK_LIFETIME = timedelta(minutes=5)
SignerDep = Annotated[ReportLinkSigner, Depends(get_link_signer)]
ProviderDep = Annotated[AnalyticsProvider, Depends(get_report_provider)]
RunnerDep = Annotated[ReportRunner, Depends(get_report_runner)]
CLIENT_INACTIVE = "Cliente inativo"
CLIENT_WITHOUT_RECIPIENTS = "Cliente sem destinatários"
router = APIRouter(dependencies=[Depends(require_user)])

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@router.get("/clients", response_model=list[ClientOut])
def read_clients(session: SessionDep):
    clients = list_clients(session)
    last_runs = get_last_runs(session, [client.id for client in clients])
    return [ClientOut.from_client(client, last_runs.get(client.id)) for client in clients]

@router.get("/clients/{client_id}", response_model=ClientOut)
def read_client(client_id: int, session: SessionDep):
    client = get_client(session, client_id)
    if not client:
        raise HTTPException(status_code=404, detail=CLIENT_NOT_FOUND)
    last_runs = get_last_runs(session, [client.id])
    return ClientOut.from_client(client, last_runs.get(client.id))

@router.post("/clients", response_model=ClientOut, status_code=201)
def add_client(data: ClientIn, session: SessionDep):
    if get_client_by_slug(session, data.slug):
        raise HTTPException(status_code=409, detail=SLUG_TAKEN)
    try:
        client = create_client(
            session, data.name, data.slug, data.ga_property_id, data.recipients
        )
    except IntegrityError:
        # Another request created the same slug between the check and the insert.
        session.rollback()
        raise HTTPException(status_code=409, detail=SLUG_TAKEN)
    return ClientOut.from_client(client, None)

@router.patch("/clients/{client_id}", response_model=ClientOut)
def edit_client(client_id: int, data: ClientUpdate, session: SessionDep):
    client = get_client(session, client_id)
    if not client:
        raise HTTPException(status_code=404, detail=CLIENT_NOT_FOUND)
    update_client(
        session,
        client,
        name=data.name,
        ga_property_id=data.ga_property_id,
        active=data.active,
        emails=data.recipients,
    )
    last_runs = get_last_runs(session, [client.id])
    return ClientOut.from_client(client, last_runs.get(client.id))

@router.get("/clients/{client_id}/preview", response_class=HTMLResponse)
def preview_report(
    client_id: int,
    period: Annotated[ReportPeriod, Query()],
    session: SessionDep,
    provider: ProviderDep,
):
    """The report email as the client receives it. Only reads: no PDF, upload, email or history."""
    client = get_client(session, client_id)
    if not client:
        raise HTTPException(status_code=404, detail=CLIENT_NOT_FOUND)
    try:
        data = provider.fetch_report(client.ga_property_id, Period.parse(period))
    except Exception as error:
        raise HTTPException(status_code=502, detail=f"{type(error).__name__}: {error}")
    return HTMLResponse(render_report(build_context(client.name, data)))

@router.post("/clients/{client_id}/resend", response_model=RunOut)
def resend_report(client_id: int, data: ResendIn, session: SessionDep, runner: RunnerDep):
    """Sends the month's report to the client's recipients again, like `--force` for one client."""
    client = get_client(session, client_id)
    if not client:
        raise HTTPException(status_code=404, detail=CLIENT_NOT_FOUND)
    if not client.active:
        raise HTTPException(status_code=409, detail=CLIENT_INACTIVE)
    if not client.recipients:
        raise HTTPException(status_code=409, detail=CLIENT_WITHOUT_RECIPIENTS)

    period = Period.parse(data.period)
    [result] = runner.run([client], period, force=True)
    if not result.success:
        raise HTTPException(status_code=502, detail=result.error)
    return RunOut.from_run(get_report_run(session, client.id, period.key), client.name)

@router.get("/runs", response_model=RunPage)
def read_runs(
    session: SessionDep,
    client_id: int | None = None,
    period: Annotated[str | None, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")] = None,
    status: RunStatus | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
):
    rows, total = list_runs(session, client_id, period, status, page, RUNS_PER_PAGE)
    return RunPage(items=[RunOut.from_run(run, name) for run, name in rows], total=total)

@router.get("/runs/periods", response_model=list[str])
def read_run_periods(session: SessionDep):
    return list_run_periods(session)

@router.get("/runs/{run_id}/pdf", response_model=PdfLink)
def read_run_pdf(run_id: int, session: SessionDep, signer: SignerDep):
    run = get_run(session, run_id)
    if not run:
        raise HTTPException(status_code=404, detail=RUN_NOT_FOUND)
    if not run.pdf_path:
        raise HTTPException(status_code=404, detail=PDF_NOT_FOUND)
    return PdfLink(url=signer.signed_url(run.pdf_path, PDF_LINK_LIFETIME))

@router.get("/settings", response_model=Settings)
def read_settings():
    """Read on each call, so the API (and the tests) start without the variable."""
    return Settings(service_account_email=get_env("SIGNER_SERVICE_ACCOUNT"))

app.include_router(router)

