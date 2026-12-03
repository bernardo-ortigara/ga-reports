from app.analytics.fake import FakeAnalyticsProvider
from app.config import get_env
from app.mailer import Mailer
from app.reporting.periods import Period
from app.reporting.report import build_context, render_report


def main() -> None:
    data = FakeAnalyticsProvider().fetch_report("123", Period(2026, 11))
    html = render_report(build_context("Clínica Sorriso", data))

    mailer = Mailer(api_key=get_env("RESEND_API_KEY"), sender=get_env("EMAIL_FROM"))
    email_id = mailer.send(
        to=[get_env("TEST_EMAIL_TO")],
        subject=f"Relatório do site – {data.period.label}",
        html=html,
    )
    print(f"Email enviado! id={email_id}")


if __name__ == "__main__":
    main()