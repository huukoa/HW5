"""Compact numeric formatting for the Inventory Management study app."""
from decimal import Decimal
import math


def format_number(value):
    """Show whole values as integers and other values with at most 6 significant digits.

    This is presentation-only: it never changes the numeric values used by calculations.
    Thousands separators and gratuitous trailing zeroes are intentionally omitted.
    """
    if isinstance(value, bool):
        return str(value)
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)
    if not math.isfinite(number):
        return str(number)
    nearest = round(number)
    if math.isclose(number, nearest, rel_tol=0.0, abs_tol=1e-10):
        return str(int(nearest))
    compact = format(number, ".6g")
    if "e" in compact.lower():
        compact = format(Decimal(compact), "f")
    if "." in compact:
        compact = compact.rstrip("0").rstrip(".")
    return compact
