from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from api.deps import get_session, require_user
from api.schemas import ClientOut
from app.db.queries import get_client, get_last_runs, list_clients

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
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    last_runs = get_last_runs(session, [client.id])
    return ClientOut.from_client(client, last_runs.get(client.id))

app.include_router(router)

