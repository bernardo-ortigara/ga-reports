import resend

class Mailer:
    def __init__(self, api_key: str, sender: str, override: str | None = None):
        resend_api_key = api_key
        self.sender = sender
        self.override = override

    def send(self, to:list[str], subject:str, html:str) -> str:
        if self.override:
            subject = f"[TESTE para {', '.join(to)}] {subject}"
            to = [self.override]
        response = resend.Emails.send({
            "from": self.sender,
            "to": to,
            "subject": subject,
            "html": html,
        })
        return response["id"]