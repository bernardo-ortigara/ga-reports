from collections.abc import Iterator
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import get_env
from app.db.database import SessionLocal

API_JWT_SECRET = get_env("API_JWT_SECRET")
ALLOWED_EMAILS = {
    email.strip().lower() for email in get_env("ALLOWED_EMAILS").split(",") if email.strip()
}

bearer = HTTPBearer(auto_error=False)

def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session

def require_user(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],) -> str:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Não autenticado")

    try:
        payload = jwt.decode(
            credentials.credentials,
            API_JWT_SECRET,
            algorithms=["HS256"],
            options={"require": ["exp", "email"]},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Não autenticado")

    email = str(payload["email"]).strip().lower()
    if email not in ALLOWED_EMAILS:
        raise HTTPException(status_code=403, detail="Acesso negado")
    return email
    