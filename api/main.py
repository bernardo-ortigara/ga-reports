from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from api.deps import get_session
from api.schemas import ClientOut
from app.db.queries import get_client, list_clients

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

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/clients", response_model=list[ClientOut])
def read_clients(session: SessionDep):
    return list_clients(session)

@app.get("/clients/{client_id}", response_model=ClientOut)
def read_client(client_id: int, session: SessionDep):
    client = get_client(session, client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    return client

