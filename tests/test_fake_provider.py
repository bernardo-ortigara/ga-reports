import pytest

from app.analytics.base import AnalyticsProvider, ReportData
from app.analytics.fake import FakeAnalyticsError, FakeAnalyticsProvider
from app.reporting.periods import Period


def test_fake_provider_follows_the_contract():
    assert isinstance(FakeAnalyticsProvider(), AnalyticsProvider)


def test_fake_provider_returns_report_for_the_requested_period():
    report = FakeAnalyticsProvider().fetch_report("123", Period(2026, 11))
    assert isinstance(report, ReportData)
    assert report.period == Period(2026, 11)


def test_fake_provider_fails_for_property_without_access():
    with pytest.raises(FakeAnalyticsError):
        FakeAnalyticsProvider().fetch_report("000000000", Period(2026, 11))