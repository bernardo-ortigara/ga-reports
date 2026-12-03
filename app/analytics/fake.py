from app.analytics.base import AnalyticsProvider, RankedItem, ReportData, Totals
from app.reporting.periods import Period


class FakeAnalyticsProvider(AnalyticsProvider):
    def fetch_report(self, property_id: str, period: Period) -> ReportData:
        if property_id == "000000000":
            raise FakeAnalyticsError("403: sem permissão para acessar esta propriedade")
        totals = Totals(
            active_users=1520,
            new_users=1100,
            sessions=2000,
            page_views=5200,
            avg_session_duration=95.5,
            engagement_rate=0.61,
        )
        previous_totals = Totals(
            active_users=1350,
            new_users=980,
            sessions=1800,
            page_views=4700,
            avg_session_duration=88.0,
            engagement_rate=0.58,
        )
        return ReportData(
            period=period,
            totals=totals,
            previous_totals=previous_totals,
            top_pages=[RankedItem("/", 2100), RankedItem("/servicos", 900), RankedItem("/contato", 400)],
            channels=[RankedItem("Busca orgânica", 1200), RankedItem("Direto", 500), RankedItem("Redes sociais", 300)],
            devices=[RankedItem("Celular", 1400), RankedItem("Computador", 600)],
        )

class FakeAnalyticsError(Exception):
    pass