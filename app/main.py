from datetime import date

from app.analytics.factory import get_provider
from app.config import get_env
from app.db.database import SessionLocal
from app.db.queries import list_active_clients
from app.mailer import Mailer
from app.reporting.periods import Period
from app.runner import ReportRunner

def main() -> None:
    period = Period.previous_month(date.today())

    mailer = Mailer(api_key=get_env("RESEND_API_KEY"), sender=get_env("EMAIL_FROM"))
    runner = ReportRunner(provider=get_provider(), mailer=mailer)

    with SessionLocal() as session:
        clients = list_active_clients(session)
        results = runner.run(clients, period)

    runner.send_summary(results, period, admin_email=get_env("ADMIN_EMAIL"))

    for result in results:
        status = "✅" if result.success else "❌"
        print(status, result.client_name, result.error or "")


if __name__ == "__main__":
    main()

