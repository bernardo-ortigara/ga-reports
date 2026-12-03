from app.reporting.formatting import compute_change, format_duration, format_number, format_percent


def test_format_number_uses_dot_as_thousands_separator():
    assert format_number(1842) == "1.842"
    assert format_number(1234567) == "1.234.567"


def test_format_percent_uses_comma():
    assert format_percent(0.612) == "61,2%"


def test_format_duration():
    assert format_duration(96) == "1min 36s"
    assert format_duration(42) == "42s"


def test_change_up_down_flat_and_none():
    assert compute_change(1842, 1645).direction == "up"
    assert compute_change(950, 1000).text == "-5,0%"
    assert compute_change(1001, 1000).direction == "flat"
    assert compute_change(500, 0) is None