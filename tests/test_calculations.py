"""Tests for the stock and working solution calculations."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from calculators import calculate_dilution, calculate_stock_from_powder, validate_inputs  # noqa: E402
from formatters import convert_to_readable_unit  # noqa: E402

MICRO = "\u00b5"


class TestStockFromPowder:
    def test_readme_example_staurosporine(self):
        # 10 mM staurosporine (MW 466.54 g/mol) in 1 mL -> 4.6654 mg
        result = calculate_stock_from_powder(466.54, 10, 1, "mM", "mL")
        assert result["mass_mg"] == pytest.approx(4.6654)
        assert result["mass_g"] == pytest.approx(0.0046654)

    def test_one_molar_in_one_litre_equals_molecular_weight_in_grams(self):
        result = calculate_stock_from_powder(180.16, 1, 1, "M", "L")
        assert result["mass_g"] == pytest.approx(180.16)

    @pytest.mark.parametrize(
        "conc, conc_unit, vol, vol_unit",
        [
            (10, "mM", 1, "mL"),
            (0.01, "M", 1, "mL"),
            (10000, f"{MICRO}M", 1, "mL"),
            (10_000_000, "nM", 1, "mL"),
            (10, "mM", 1000, f"{MICRO}L"),
            (10, "mM", 0.001, "L"),
        ],
    )
    def test_equivalent_unit_combinations_give_same_mass(self, conc, conc_unit, vol, vol_unit):
        result = calculate_stock_from_powder(466.54, conc, vol, conc_unit, vol_unit)
        assert result["mass_mg"] == pytest.approx(4.6654)

    def test_mass_scales_linearly_with_volume(self):
        small = calculate_stock_from_powder(300.0, 10, 1, "mM", "mL")
        large = calculate_stock_from_powder(300.0, 10, 5, "mM", "mL")
        assert large["mass_mg"] == pytest.approx(5 * small["mass_mg"])

    def test_volume_is_returned_unchanged(self):
        result = calculate_stock_from_powder(300.0, 10, 2.5, "mM", "mL")
        assert result["volume"] == 2.5
        assert result["volume_unit"] == "mL"


class TestDilution:
    def test_tenfold_dilution(self):
        result = calculate_dilution(10, 1, 10, "mM", "mL")
        assert result["error"] is False
        assert result["stock_volume"] == pytest.approx(1.0)
        assert result["solvent_volume"] == pytest.approx(9.0)
        assert result["dilution_factor"] == pytest.approx(10.0)

    def test_readme_example_10mM_to_20uM(self):
        # The app converts 20 µM into the stock unit (0.02 mM) before calling the function
        result = calculate_dilution(10, 0.02, 500, "mM", f"{MICRO}L")
        assert result["stock_volume"] == pytest.approx(1.0)
        assert result["solvent_volume"] == pytest.approx(499.0)
        assert result["dilution_factor"] == pytest.approx(500.0)

    def test_c1v1_equals_c2v2(self):
        result = calculate_dilution(50, 7, 3, "mM", "mL")
        assert 50 * result["stock_volume"] == pytest.approx(7 * 3)
        assert result["stock_volume"] + result["solvent_volume"] == pytest.approx(3)

    def test_same_concentration_needs_no_solvent(self):
        result = calculate_dilution(5, 5, 2, "mM", "mL")
        assert result["stock_volume"] == pytest.approx(2)
        assert result["solvent_volume"] == pytest.approx(0)

    def test_target_above_stock_returns_error(self):
        result = calculate_dilution(1, 10, 1, "mM", "mL")
        assert result["error"] is True
        assert "cannot exceed" in result["message"]


class TestValidateInputs:
    def test_valid_inputs(self):
        assert validate_inputs(molecular_weight=466.54, concentration=10, volume=1) == (True, "")

    @pytest.mark.parametrize(
        "kwargs",
        [
            {"molecular_weight": 0},
            {"molecular_weight": -1},
            {"concentration": 0},
            {"volume": -5},
        ],
    )
    def test_non_positive_values_are_rejected(self, kwargs):
        is_valid, message = validate_inputs(**kwargs)
        assert is_valid is False
        assert "positive" in message


class TestReadableUnits:
    def test_small_millilitre_volume_becomes_microlitre(self):
        value, unit = convert_to_readable_unit(0.0005, "mL")
        assert value == pytest.approx(0.5)
        assert unit == f"{MICRO}L"

    def test_normal_volume_stays_unchanged(self):
        value, unit = convert_to_readable_unit(500, f"{MICRO}L")
        assert value == pytest.approx(500)
        assert unit == f"{MICRO}L"
