from sqlalchemy import select

from app.config import get_env
from app.db.database import SessionLocal
from app.db.models import Client, Recipient

DEMO_CLIENTS = [
    {"name": "Padaria do João (demo)", "slug": "demo-padaria", "ga_property_id": "111111111"},
    {"name": "Clínica Sorriso (demo)", "slug": "demo-clinica", "ga_property_id": "222222222"},
    {"name": "Loja Sem Acesso (demo)", "slug": "demo-sem-acesso", "ga_property_id": "000000000"},
]


def main() -> None:
    user, domain = get_env("TEST_EMAIL_TO").split("@")

    with SessionLocal() as session:
        for data in DEMO_CLIENTS:
            existing = session.scalar(select(Client).where(Client.slug == data["slug"]))
            if existing:
                print(f"Já existe: {data['slug']}")
                continue

            client = Client(**data)
            client.recipients.append(Recipient(email=f"{user}+{data['slug']}@{domain}"))
            session.add(client)
            print(f"Criado: {data['name']}")

        session.commit()

        print("\nClientes no banco:")
        for client in session.scalars(select(Client).order_by(Client.name)):
            emails = ", ".join(r.email for r in client.recipients)
            print(f"  {client.id} | {client.slug} | {emails}")


if __name__ == "__main__":
    main()