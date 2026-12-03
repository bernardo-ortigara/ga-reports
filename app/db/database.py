from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import get_env

engine = create_engine(get_env("DATABASE_URL"), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)