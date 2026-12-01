from app.config import get_env
from app.mailer import Mailer


def main() -> None:
    mailer = Mailer(
        api_key=get_env("RESEND_API_KEY"),
        sender=get_env("EMAIL_FROM"),
    )
    email_id = mailer.send(
        to=[get_env("TEST_EMAIL_TO")],
        subject="Teste do GA Reports",
        html="<h1>Funcionou! 🎉</h1><p>Primeiro email enviado pelo GA Reports.</p>",
    )
    print(f"Email enviado! id={email_id}")


if __name__ == "__main__":
    main()