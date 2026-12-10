from dataclasses import dataclass

import resend


@dataclass
class Attachment:
    filename: str
    content: bytes


class Mailer:
    def __init__(self, api_key: str, sender: str, override: str | None = None):
        resend_api_key = api_key
        self.sender = sender
        self.override = override

    def send(self, to:list[str], subject:str, html:str, attachment: Attachment | None = None) -> str:
        if self.override:
            subject = f"[TESTE para {', '.join(to)}] {subject}"
            to = [self.override]
        params = {
            "from": self.sender,
            "to": to,
            "subject": subject,
            "html": html,
        }
        if attachment:
            params["attachments"] = [{"filename": attachment.filename, "content": list(attachment.content)}]
        response = resend.Emails.send(params)
        return response["id"]
