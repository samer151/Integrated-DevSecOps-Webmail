import json
import sys
from collections import Counter

REPORT = "reports/trivy-results.json"
BLOCKING = {"HIGH", "CRITICAL"}

try:
    with open(REPORT, encoding="utf-8") as file:
        report = json.load(file)
except (OSError, json.JSONDecodeError) as error:
    print(f"ERROR: Cannot read Trivy report: {error}")
    sys.exit(2)

counts = Counter()

for result in report.get("Results", []):
    for category in ("Vulnerabilities", "Misconfigurations"):
        for finding in result.get(category) or []:
            severity = finding.get("Severity", "UNKNOWN").upper()
            counts[severity] += 1

print("===== SECURITY RISK ASSESSMENT =====")

for severity in ("CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"):
    print(f"{severity}: {counts[severity]}")

if any(counts[level] for level in BLOCKING):
    print("BLOCKED: HIGH/CRITICAL findings detected.")
    sys.exit(1)

print("PASSED: No HIGH or CRITICAL findings.")
sys.exit(0)
