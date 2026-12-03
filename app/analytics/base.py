from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.reporting.periods import Period

@dataclass
class Totals:
    active_users: int
    new_users: int
    sessions: int
    page_views: int
    avg_session_duration: float
    engagement_rate: float

@dataclass
class RankedItem:
    label: str
    value: int

@dataclass
class ReportData:
    period: Period
    totals: Totals
    previous_totals: Totals
    top_pages: list[RankedItem]
    channels: list[RankedItem]
    devices: list[RankedItem]

class AnalyticsProvider(ABC):
    @abstractmethod
    def fetch_report(self, property_id: str, period: Period) -> ReportData:
        pass