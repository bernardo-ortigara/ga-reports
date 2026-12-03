from app.analytics.base import RankedItem
from app.analytics.fake import FakeAnalyticsProvider
from app.reporting.periods import Period
from app.reporting.report import build_context, build_ranking, render_report


def test_ranking_bar_is_proportional_to_the_first_item():
    ranking = build_ranking([RankedItem("/", 2000), RankedItem("/contato", 500)])
    assert ranking[0]["share"] == 100
    assert ranking[1]["share"] == 25


def test_ranking_handles_empty_list():
    assert build_ranking([]) == []


def test_rendered_email_has_client_name_and_no_missing_variables():
    data = FakeAnalyticsProvider().fetch_report("123", Period(2026, 11))
    html = render_report(build_context("Clínica Sorriso", data))
    assert "Clínica Sorriso" in html
    assert "novembro de 2026" in html
    assert "{{" not in html