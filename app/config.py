import os

from dotenv import load_dotenv

load_dotenv()

def get_env(name:str )-> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Variável de ambiente não encontrada: {name}. Confira seu .env")
    return value