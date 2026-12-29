"""Tests for the navigation sensors"""

import pytest

from custom_components.teslafi.sensor import (
    SENSORS,
    _optional_number,
    _optional_text,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, None),
        ("", None),
        ("NULL", None),
        ("No Tagged Location Found", None),
        ("Home", "Home"),
    ],
)
def test_optional_text(value, expected):
    """TeslaFi's empty values become None and real text is kept."""
    assert _optional_text(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, None),
        ("", None),
        ("NULL", None),
        ("0", 0.0),
        ("53", 53.0),
        ("17.5", 17.5),
    ],
)
def test_optional_number(value, expected):
    """Empty values become None, while zero is kept as a real value."""
    assert _optional_number(value) == expected


def test_minutes_to_arrival_updates_before_destination():
    """Automations triggered by a new destination must see the matching ETA."""
    keys = [description.key for description in SENSORS]

    assert keys.index("minutes_to_arrival") < keys.index("destination_name")
