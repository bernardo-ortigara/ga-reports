from datetime import date
from pathlib import Path

from app.analytics.factory import get_provider
from app.config import get_env, get_optional_env
from app.db.database import SessionLocal
from app.db.queries import list_active_clients
from app.mailer import Mailer
from app.reporting.periods import Period
from app.runner import ReportRunner
from app.db.history import ReportHistory
from app.dry_run import FileMailer, NoHistory
from app.storage.gcs import GCSReportStorage
from app.storage.local import LocalReportStorage


import sys

import argparse

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Envia os relatórios mensais do GA4.")
    parser.add_argument("--month", help="Mês do relatório, no formato AAAA-MM. Padrão: o mês anterior.")
    parser.add_argument("--client", help="Slug de um cliente, para enviar só para ele.")
    parser.add_argument("--force", action="store_true", help="Reenvia mesmo para quem já recebeu o relatório do mês.")
    parser.add_argument("--dry-run", action="store_true", help="Gera os emails em output/dry-run/, sem enviar nem registrar nada.")
    return parser.parse_args()

def main() -> None:
    args = parse_args()
    if args.month:
        period = Period.parse(args.month)
    else:
        period = Period.previous_month(date.today())

    if args.dry_run:
        mailer = FileMailer(Path("output/dry-run"))
        storage = LocalReportStorage(Path("output/dry-run"))
    else:
        override = get_optional_env("EMAIL_OVERRIDE")
        if get_env("ENVIRONMENT") != "production" and not override:
            raise RuntimeError(
                "Fora de produção, defina EMAIL_OVERRIDE no .env para não enviar emails a clientes reais."
            )
        mailer = Mailer(api_key=get_env("RESEND_API_KEY"), sender=get_env("EMAIL_FROM"), override=override)
        storage = GCSReportStorage(get_env("REPORTS_BUCKET"))

    with SessionLocal() as session:
        history = NoHistory() if args.dry_run else ReportHistory(session)
        runner = ReportRunner(provider=get_provider(), mailer=mailer, history=history, storage=storage)
        clients = list_active_clients(session, slug=args.client)
        if not clients:
            print("Nenhum cliente ativo encontrado.")
            return
        results = runner.run(clients, period, force=args.force)

    runner.send_summary(results, period, admin_email=get_env("ADMIN_EMAIL"))

    for result in results:
        status = "⏭️" if result.skipped else ("✅" if result.success else "❌")
        print(status, result.client_name, result.error or "")

    if any(not result.success for result in results):
        sys.exit(1)

if __name__ == "__main__":
    main()

