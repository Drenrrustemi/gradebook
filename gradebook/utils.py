"""Utility helpers for the gradebook application."""


def parse_grade(value) -> float:
    """Parse and validate a grade value.

    Args:
        value: Raw grade input — string or number.

    Returns:
        float: The validated grade in [0, 100].

    Raises:
        ValueError: If the value is not numeric or outside 0-100.
    """
    try:
        grade = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"'{value}' is not a valid number.")
    if not (0.0 <= grade <= 100.0):
        raise ValueError(
            f"Grade {grade} is out of range. Must be between 0 and 100."
        )
    return grade


def format_average(avg: float) -> str:
    """Format a numeric average to two decimal places.

    Args:
        avg: Numeric average.

    Returns:
        str: Formatted string, e.g. '87.50'.
    """
    return f"{avg:.2f}"


def letter_grade(avg: float) -> str:
    """Convert a numeric average to a letter grade.

    Args:
        avg: Numeric average (0-100).

    Returns:
        str: Letter grade A-F.
    """
    if avg >= 90:
        return "A"
    if avg >= 80:
        return "B"
    if avg >= 70:
        return "C"
    if avg >= 60:
        return "D"
    return "F"
