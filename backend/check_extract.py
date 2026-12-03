# backend/check_extract.py
# Checks that the extractor returns test values from a sample report.

import sys
from services.extractor import extract_report

path = sys.argv[1] if len(sys.argv) > 1 else "samples/sample1.pdf"
results = extract_report(path)

for item in results:
    print(f"{item['test']}: {item['value']} {item['unit']} (range: {item['printed_range']})")

print(f"\nTotal values found: {len(results)}")