import hashlib
import random

from app.analytics.base import AnalyticsProvider, RankedItem, ReportData, Totals
from app.reporting.periods import Period

PAGES = ["/", "/servicos", "/contato"]
CHANNELS = ["Busca orgânica", "Direto", "Redes sociais"]
DEVICES = ["Celular", "Computador"]


class FakeAnalyticsProvider(AnalyticsProvider):
    """Believable numbers that differ by property and month.

    The same (property, period) always gives the same report: every value
    comes from a seed derived from the inputs, never from global randomness.
    """

    def fetch_report(self, property_id: str, period: Period) -> ReportData:
        if property_id == "000000000":
            raise FakeAnalyticsError("403: sem permissão para acessar esta propriedade")
        totals = _totals(property_id, period)
        rng = _rng(property_id, period.key, "rankings")
        return ReportData(
            period=period,
            totals=totals,
            previous_totals=_totals(property_id, period.previous()),
            top_pages=_split(PAGES, totals.page_views * rng.uniform(0.6, 0.8), rng),
            channels=_split(CHANNELS, totals.sessions, rng),
            devices=_split(DEVICES, totals.sessions, rng),
        )


class FakeAnalyticsError(Exception):
    pass


def _rng(*parts: str) -> random.Random:
    """A generator seeded from the parts. Python's hash() changes between runs."""
    digest = hashlib.sha256(":".join(parts).encode()).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def _totals(property_id: str, period: Period) -> Totals:
    site_size = _rng(property_id).randint(800, 6000)
    rng = _rng(property_id, period.key)
    sessions = round(site_size * rng.uniform(0.75, 1.25))
    active_users = round(sessions * rng.uniform(0.65, 0.85))
    return Totals(
        active_users=active_users,
        new_users=round(active_users * rng.uniform(0.6, 0.8)),
        sessions=sessions,
        page_views=round(sessions * rng.uniform(2.0, 3.2)),
        avg_session_duration=round(rng.uniform(60, 180), 1),
        engagement_rate=round(rng.uniform(0.45, 0.72), 2),
    )


def _split(labels: list[str], total: float, rng: random.Random) -> list[RankedItem]:
    """Shares of the total for each label, largest first."""
    weights = sorted((rng.uniform(0.2, 1.0) ** 2 for _ in labels), reverse=True)
    scale = total / sum(weights)
    return [RankedItem(label, round(w * scale)) for label, w in zip(labels, weights)]
