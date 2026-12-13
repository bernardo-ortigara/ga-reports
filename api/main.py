from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api.deps import get_session, require_user
from api.schemas import ClientIn, ClientOut, ClientUpdate
from app.db.queries import (
    create_client,
    get_client,
    get_client_by_slug,
    get_last_runs,
    list_clients,
    update_client,
)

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

app.include_router(router)

