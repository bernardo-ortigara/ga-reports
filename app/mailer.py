import resend

class Mailer:
    def __init__(self, api_key: str, sender: str):
        resender_api_key = api_key
        self.sender = sender

    def send(self, to:list[str], subject:str, html:str) -> str:
        response = resend.Emails.send({
            "from": self.sender,
            "to": to,
            "subject": subject,
            "html": html,
        })
        return response["id"]