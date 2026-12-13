from datetime import date
from pathlib import Path

from app.analytics.factory import get_provider
from app.config import get_env
from app.db.database import SessionLocal
from app.db.queries import list_active_clients
from app.reporting.periods import Period
from app.runner import ReportRunner
from app.dry_run import FileMailer, NoHistory
from app.storage.local import LocalReportStorage
from app.wiring import build_report_runner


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

    with SessionLocal() as session:
        if args.dry_run:
            output_dir = Path("output/dry-run")
            runner = ReportRunner(
                provider=get_provider(),
                mailer=FileMailer(output_dir),
                history=NoHistory(),
                storage=LocalReportStorage(output_dir),
            )
        else:
            # Refuses to send outside production without EMAIL_OVERRIDE.
            runner = build_report_runner(session)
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

