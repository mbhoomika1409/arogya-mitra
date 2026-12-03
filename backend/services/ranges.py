# backend/services/ranges.py
# Fallback normal ranges, used when the report does not print its own range.
# Ranges vary by lab, age, and sex, so the printed range on the report wins.

REFERENCE_RANGES = {
    "hemoglobin":         {"low": 12.0, "high": 17.5, "unit": "g/dL"},
    "fasting glucose":    {"low": 70,   "high": 100,  "unit": "mg/dL"},
    "total cholesterol":  {"low": None, "high": 200,  "unit": "mg/dL"},
    "tsh":                {"low": 0.4,  "high": 4.0,  "unit": "mIU/L"},
    "wbc":                {"low": 4000, "high": 11000, "unit": "cells/cumm"},
    "platelets":          {"low": 150000, "high": 450000, "unit": "cells/cumm"},
    "creatinine":         {"low": 0.6,  "high": 1.3,  "unit": "mg/dL"},
    "vitamin d":          {"low": 20,  "high": 100, "unit": "ng/mL"},
    "serum iron":         {"low": 60,  "high": 170, "unit": "mcg/dL"},
    "uric acid":          {"low": 3.5, "high": 7.2, "unit": "mg/dL"},
}


def get_range(test_name: str):
    """Return the fallback range for a test, or None if we don't know it."""
    return REFERENCE_RANGES.get(test_name.strip().lower())
