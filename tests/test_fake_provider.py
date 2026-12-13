import pytest

from app.analytics.base import AnalyticsProvider, ReportData
from app.analytics.fake import FakeAnalyticsError, FakeAnalyticsProvider
from app.reporting.periods import Period


def fetch(property_id: str, period: Period) -> ReportData:
    return FakeAnalyticsProvider().fetch_report(property_id, period)


def test_fake_provider_follows_the_contract():
    assert isinstance(FakeAnalyticsProvider(), AnalyticsProvider)


def test_fake_provider_returns_report_for_the_requested_period():
    report = fetch("123", Period(2026, 11))
    assert isinstance(report, ReportData)
    assert report.period == Period(2026, 11)


def test_fake_provider_fails_for_property_without_access():
    with pytest.raises(FakeAnalyticsError):
        fetch("000000000", Period(2026, 11))


def test_same_property_and_month_give_the_same_report():
    assert fetch("123", Period(2026, 11)) == fetch("123", Period(2026, 11))


def test_two_months_of_the_same_property_differ():
    assert fetch("123", Period(2026, 11)).totals != fetch("123", Period(2026, 10)).totals


def test_two_properties_in_the_same_month_differ():
    assert fetch("123", Period(2026, 11)).totals != fetch("456", Period(2026, 11)).totals


@pytest.mark.parametrize("period", [Period(2026, 11), Period(2026, 1)])
def test_previous_totals_equal_the_previous_month(period):
    assert fetch("123", period).previous_totals == fetch("123", period.previous()).totals


def test_numbers_are_believable():
    for month in range(1, 13):
        report = fetch("123", Period(2026, month))
        totals = report.totals
        assert 0 < totals.new_users <= totals.active_users <= totals.sessions
        assert totals.page_views > totals.sessions
        assert 0 < totals.engagement_rate < 1
        for ranking in (report.top_pages, report.channels, report.devices):
            values = [item.value for item in ranking]
            assert values == sorted(values, reverse=True)
            assert all(value > 0 for value in values)
