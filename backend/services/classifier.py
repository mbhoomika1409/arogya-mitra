# backend/services/classifier.py
# Decides whether each value is HIGH, LOW, or NORMAL.

import re
from services.ranges import get_range


def parse_range(text: str):
    """Turn a printed range like '12.0 - 17.5' into (low, high). Returns None if unclear."""
    if not text:
        return None
    numbers = re.findall(r"\d+(?:\.\d+)?", text)
    if len(numbers) == 2:
        return float(numbers[0]), float(numbers[1])
    if len(numbers) == 1 and "<" in text:
        return None, float(numbers[0])
    return None


def classify_value(value: float, low, high) -> str:
    """Compare a value to its range and return HIGH, LOW, or NORMAL."""
    if high is not None and value > high:
        return "HIGH"
    if low is not None and value < low:
        return "LOW"
    return "NORMAL"


def classify_result(item: dict) -> dict:
    """Add normal_range and status to one extracted test result."""
    printed = parse_range(item.get("printed_range", ""))

    if printed:
        low, high = printed
        range_text = item["printed_range"]
    else:
        fallback = get_range(item["test"])
        if fallback:
            low, high = fallback["low"], fallback["high"]
            range_text = f"{low} - {high}" if low is not None else f"< {high}"
        else:
            return {**item, "normal_range": "Not available", "status": "UNKNOWN"}

    status = classify_value(float(item["value"]), low, high)
    return {**item, "normal_range": range_text, "status": status}
