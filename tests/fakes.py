"""Fakes for the sending pieces. None of them calls Google or Resend."""

from app.storage.base import report_pdf_path


class SpyMailer:
    def __init__(self, fail: bool = False):
        self.fail = fail
        self.sent = []

    def send(self, to, subject, html, attachment=None):
        if self.fail:
            raise RuntimeError("email refused")
        self.sent.append({"to": to, "subject": subject, "attachment": attachment})
        return f"email-{len(self.sent)}"


class FakeStorage:
    def __init__(self, fail: bool = False):
        self.fail = fail
        self.saved = []

    def save(self, client, period, pdf):
        if self.fail:
            raise RuntimeError("upload failed")
        path = report_pdf_path(client, period)
        self.saved.append((path, pdf))
        return path
