# src/formatters.py
"""
Number formatting utilities for drug dosage calculator.

This module handles:
- Dynamic decimal precision based on measurement accuracy
- Removing trailing zeros
- Unit-aware formatting
- Input validation for decimal separators

Author: Steffi
Created: 2024-11-21
"""

from decimal import ROUND_HALF_UP, Decimal


# Finest step shown for a volume, from the volume setting of common pipettes
# (P2, P20, P200, P1000). Each entry is (largest volume in µL, step in µL).
PIPETTE_STEPS_UL = (
    (Decimal("2"), Decimal("0.01")),
    (Decimal("20"), Decimal("0.02")),
    (Decimal("200"), Decimal("0.2")),
)
LARGE_VOLUME_STEP_UL = Decimal("1")
SMALLEST_PIPETTE_VOLUME_UL = Decimal("0.2")

MICROLITRES_PER_UNIT = {
    "µL": Decimal("1"),
    "µl": Decimal("1"),
    "mL": Decimal("1000"),
    "ml": Decimal("1000"),
    "L": Decimal("1000000"),
}


def _round_significant(value, digits):
    """Round a Decimal to a number of significant digits."""
    return value.quantize(Decimal(1).scaleb(value.adjusted() - digits + 1), ROUND_HALF_UP)


def _round_to_step(value, step):
    """Round a Decimal to the nearest multiple of step."""
    return (value / step).quantize(Decimal(1), ROUND_HALF_UP) * step


def _round_volume(value, unit):
    """Round a volume to what a pipette (below 1 mL) or a cylinder can measure."""
    volume_ul = value * MICROLITRES_PER_UNIT[unit]
    if volume_ul < SMALLEST_PIPETTE_VOLUME_UL:
        return _round_significant(value, 3)
    if unit in ("mL", "ml", "L") and volume_ul >= 1000:
        return _round_significant(value, 4)
    for largest_volume, step in PIPETTE_STEPS_UL:
        if volume_ul <= largest_volume:
            break
    else:
        step = LARGE_VOLUME_STEP_UL
    return _round_to_step(volume_ul, step) / MICROLITRES_PER_UNIT[unit]


def _round_mass(value):
    """Round a mass in mg to 0.01 mg, keeping three digits below 1 mg."""
    if value < 1:
        return _round_significant(value, 3)
    return value.quantize(Decimal("0.01"), ROUND_HALF_UP)


def format_number(value, unit=None):
    """
    Format a number for display.

    Parameters
    ----------
    value : float
        The number to format.
    unit : str, optional
        Unit of a calculated amount: a volume ('µL', 'mL', 'L'), a mass ('mg')
        or 'x' for a dilution factor. Leave it out for values the user entered.

    Returns
    -------
    str
        Formatted number, never in scientific notation.

    Examples
    --------
    >>> format_number(5.234567, 'µL')
    '5.24'
    >>> format_number(123.45, 'µL')
    '123.4'
    >>> format_number(499.123, 'µL')
    '499'
    >>> format_number(0.0149, 'mg')
    '0.0149'
    >>> format_number(180.16)
    '180.16'

    Notes
    -----
    Volumes are rounded to a step that can be set on the pipette:

    - up to 2 µL (P2): 0.01 µL
    - up to 20 µL (P20): 0.02 µL
    - up to 200 µL (P200): 0.2 µL
    - above 200 µL (P1000): 1 µL

    Volumes below 0.2 µL cannot be pipetted directly and keep three significant
    digits, see `pipetting_note`. From 1 mL in mL or L, four digits are kept.
    """
    if value is None or value == 0:
        return "0"

    # 12 digits remove floating point noise such as 0.30000000000000004
    exact = Decimal(f"{abs(value):.12g}")

    if unit in MICROLITRES_PER_UNIT:
        rounded = _round_volume(exact, unit)
    elif unit == "mg":
        rounded = _round_mass(exact)
    elif unit == "x":
        rounded = _round_significant(exact, 4) if exact < 1000 else exact.quantize(Decimal(1), ROUND_HALF_UP)
    else:
        rounded = exact

    text = f"{rounded:f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return f"-{text}" if value < 0 else text


def pipetting_note(volume, unit):
    """
    Return a warning if a volume is too small for a standard pipette.

    Parameters
    ----------
    volume : float
        Volume to pipette.
    unit : str
        Unit of the volume ('µL', 'mL' or 'L').

    Returns
    -------
    str
        The warning, or an empty string if the volume can be pipetted.
    """
    if not volume or unit not in MICROLITRES_PER_UNIT:
        return ""
    volume_ul = Decimal(f"{volume:.12g}") * MICROLITRES_PER_UNIT[unit]
    if volume_ul >= SMALLEST_PIPETTE_VOLUME_UL:
        return ""
    return (
        f"{format_number(volume, unit)} {unit} is below the range of a standard pipette "
        f"({SMALLEST_PIPETTE_VOLUME_UL} µL). Make an intermediate dilution first."
    )


def validate_decimal_input(input_string):
    """
    Validate that user input uses period (.) not comma (,) for decimals.
    
    Why this is needed: Python expects "5.2" but German users might type "5,2"
    because that's their system locale. This catches the error early with a
    helpful message.
    
    Parameters
    ----------
    input_string : str
        The raw input from the user
        
    Returns
    -------
    tuple of (bool, str, str)
        - is_valid: True if input is valid
        - cleaned_value: The value as a string (with . not ,)
        - error_message: Error message if invalid, empty string if valid
        
    Examples
    --------
    >>> validate_decimal_input("5.2")
    (True, "5.2", "")
    >>> validate_decimal_input("5,2")
    (False, "5,2", "Please use period (.) for decimals, not comma (,)")
    >>> validate_decimal_input("abc")
    (False, "abc", "Please enter a valid number")
    """
    # Strip whitespace
    input_string = input_string.strip()
    
    # Empty input
    if not input_string:
        return (False, "", "Please enter a value")
    
    # Check if comma is used instead of period
    if ',' in input_string:
        return (
            False, 
            input_string,
            "Please use period (.) for decimals, not comma (,)"
        )
    
    # Try to convert to float to check if it's a valid number
    try:
        float(input_string)
        return (True, input_string, "")
    except ValueError:
        return (
            False,
            input_string,
            "Please enter a valid number"
        )


def format_result_with_unit(value, unit):
    """
    Format a number with its unit, using appropriate precision.
    
    Parameters
    ----------
    value : float
        The numeric value
    unit : str
        The unit (e.g., 'µl', 'mg', 'mM')
        
    Returns
    -------
    str
        Formatted string like "5.23 mg" or "250 µl"
        
    Examples
    --------
    >>> format_result_with_unit(5.234, 'mg')
    '5.23 mg'
    >>> format_result_with_unit(499.0, 'µl')
    '499 µl'
    """
    formatted_number = format_number(value, unit)
    return f"{formatted_number} {unit}"


def convert_to_readable_unit(value, current_unit):
    """
    Convert a volume below 1 mL to µL, and a volume below 1 L to mL.

    Parameters
    ----------
    value : float
        The volume value.
    current_unit : str
        Current unit ('L', 'mL', 'µL').

    Returns
    -------
    tuple
        (converted_value, new_unit)

    Examples
    --------
    >>> convert_to_readable_unit(0.0005, 'mL')
    (0.5, 'µL')
    >>> convert_to_readable_unit(0.05, 'L')
    (50.0, 'mL')
    >>> convert_to_readable_unit(500, 'µL')
    (500, 'µL')
    """
    if current_unit == "L" and value < 1:
        value, current_unit = value * 1000, "mL"
    if current_unit == "mL" and value < 1:
        value, current_unit = value * 1000, "µL"
    return (value, current_unit)
