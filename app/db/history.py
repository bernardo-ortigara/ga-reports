from sqlalchemy.orm import Session

from app.db.models import RunStatus
from app.db.queries import save_report_run, was_report_sent


class ReportHistory:
    def __init__(self, session: Session):
        self.session = session

    def was_sent(self, client_id: int, period_key: str) -> bool:
        return was_report_sent(self.session, client_id, period_key)

    def record_sent(self, client_id: int, period_key: str, email_id: str) -> None:
        save_report_run(self.session, client_id, period_key, RunStatus.SENT, email_id=email_id)

    def record_failed(self, client_id: int, period_key: str, error: str) -> None:
        save_report_run(self.session, client_id, period_key, RunStatus.FAILED, error=error)