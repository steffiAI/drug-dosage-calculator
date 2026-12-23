"""Tests that displayed amounts are accurate and can be set on a pipette."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from formatters import convert_to_readable_unit, format_number, pipetting_note  # noqa: E402

UL = "\u00b5L"


@pytest.mark.parametrize(
    "volume, expected",
    [
        (0.0149, "0.0149"),
        (0.25, "0.25"),
        (1.234, "1.23"),
        (5.234567, "5.24"),
        (12.345, "12.34"),
        (19.995, "20"),
        (25.789, "25.8"),
        (123.45, "123.4"),
        (199.95, "200"),
        (499.123, "499"),
        (876.55, "877"),
        (1500, "1500"),
    ],
)
def test_volumes_follow_pipette_steps(volume, expected):
    assert format_number(volume, UL) == expected


@pytest.mark.parametrize("largest, step", [(2, 0.01), (20, 0.02), (200, 0.2), (1000, 1)])
def test_every_volume_can_be_set_on_the_pipette(largest, step):
    smallest = largest / 10 if largest < 1000 else 200
    for index in range(1001):
        volume = smallest + (largest - smallest) * index / 1000
        shown = float(format_number(volume, UL))
        assert shown / step == pytest.approx(round(shown / step), abs=1e-6)
        assert abs(shown - volume) <= step / 2 + 1e-9


@pytest.mark.parametrize("exponent", range(-6, 7))
@pytest.mark.parametrize("unit", [UL, "mL", "L", "mg", "x", None])
def test_rounding_never_changes_an_amount_by_more_than_2_5_percent(exponent, unit):
    for mantissa in range(100, 1000):
        value = mantissa / 100 * 10.0**exponent
        shown = format_number(value, unit)
        assert "e" not in shown.lower()
        assert float(shown) == pytest.approx(value, rel=0.0251)


@pytest.mark.parametrize("mass, expected", [(0.0149, "0.0149"), (0.95, "0.95"), (4.6654, "4.67"), (12.345, "12.35"), (180160, "180160")])
def test_masses(mass, expected):
    assert format_number(mass, "mg") == expected


@pytest.mark.parametrize("value, expected", [(180.16, "180.16"), (466.54, "466.54"), (0.015, "0.015"), (0.1 + 0.2, "0.3"), (10000000, "10000000"), (0.00001, "0.00001"), (0, "0"), (None, "0")])
def test_entered_values_are_shown_as_entered(value, expected):
    assert format_number(value) == expected


@pytest.mark.parametrize(
    "value, unit, expected",
    [(0.0149, "L", (14.9, "mL")), (0.0000149, "L", (14.9, UL)), (0.0149, "mL", (14.9, UL)), (1.5, "L", (1.5, "L")), (0.05, UL, (0.05, UL))],
)
def test_readable_unit(value, unit, expected):
    converted, converted_unit = convert_to_readable_unit(value, unit)
    assert (converted, converted_unit) == (pytest.approx(expected[0]), expected[1])


def test_note_only_for_volumes_below_the_pipette_range():
    assert "intermediate dilution" in pipetting_note(0.05, UL)
    assert "0.05" in pipetting_note(0.05, UL)
    assert pipetting_note(0.2, UL) == ""
    assert pipetting_note(1, "mL") == ""
    assert pipetting_note(0, UL) == ""
