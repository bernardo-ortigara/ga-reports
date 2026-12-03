from datetime import date

from app.reporting.periods import Period


def test_previous_month_in_the_middle_of_the_year():
    assert Period.previous_month(date(2026, 12, 5)) == Period(2026, 11)


def test_previous_month_in_january_goes_to_december_of_last_year():
    assert Period.previous_month(date(2027, 1, 5)) == Period(2026, 12)


def test_previous_of_a_period():
    assert Period(2026, 11).previous() == Period(2026, 10)


def test_start_and_end_of_month():
    period = Period(2026, 11)
    assert period.start == date(2026, 11, 1)
    assert period.end == date(2026, 11, 30)


def test_end_of_february_in_leap_year():
    assert Period(2028, 2).end == date(2028, 2, 29)


def test_key_has_two_digit_month():
    assert Period(2026, 3).key == "2026-03"