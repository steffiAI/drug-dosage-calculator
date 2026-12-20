"""Tests that PDF protocols are created, including drug names with special characters."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from calculators import calculate_dilution, calculate_stock_from_powder  # noqa: E402
from pdf_export import PDFExporter  # noqa: E402

STOCK_INPUTS = {
    "molecular_weight": 384.24,
    "target_concentration": 10,
    "concentration_unit": "mM",
    "target_volume": 1,
    "volume_unit": "mL",
}
WORKING_INPUTS = {
    "stock_concentration": 10,
    "stock_concentration_unit": "mM",
    "target_concentration": 20,
    "target_concentration_unit": "\u00b5M",
    "target_volume": 500,
    "volume_unit": "\u00b5L",
}


def _is_pdf(path: Path) -> bool:
    return path.exists() and path.read_bytes()[:5] == b"%PDF-"


def test_stock_protocol_pdf(tmp_path):
    results = calculate_stock_from_powder(384.24, 10, 1, "mM", "mL")
    pdf = PDFExporter(output_dir=str(tmp_path)).export_calculation(
        "Stock from Powder", "Bortezomib", STOCK_INPUTS, results, "DMSO",
        filepath=tmp_path / "stock.pdf",
    )
    assert _is_pdf(Path(pdf))


def test_working_protocol_pdf(tmp_path):
    results = calculate_dilution(10, 0.02, 500, "mM", "\u00b5L")
    pdf = PDFExporter(output_dir=str(tmp_path)).export_calculation(
        "Working from Stock", "Bortezomib", WORKING_INPUTS, results, "medium",
        filepath=tmp_path / "working.pdf",
    )
    assert _is_pdf(Path(pdf))


def test_special_characters_in_names_do_not_break_pdf(tmp_path):
    results = calculate_stock_from_powder(300.0, 10, 1, "mM", "mL")
    pdf = PDFExporter(output_dir=str(tmp_path)).export_calculation(
        "Stock from Powder", "Drug <A> & B", STOCK_INPUTS, results, "H2O <sterile>",
        filepath=tmp_path / "special.pdf",
    )
    assert _is_pdf(Path(pdf))
