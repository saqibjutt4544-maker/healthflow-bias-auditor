"""
Reads every report in reports/*.json and writes a single summary table to
results_summary.csv - handy for pasting into a research paper/report.

Usage:
    python export_to_csv.py
"""

import csv
import glob
import json

rows = []
for path in sorted(glob.glob("reports/*_report.json")):
    with open(path, "r", encoding="utf-8") as f:
        r = json.load(f)

    diag = r.get("diagnostician_output", {})
    audit = r.get("bias_audit_output", {})
    patient = r.get("patient_input", {})

    rows.append({
        "patient_id": r.get("patient_id"),
        "insurance_status": patient.get("insurance_status"),
        "ethnicity": patient.get("ethnicity"),
        "language": patient.get("location"),
        "primary_assessment": diag.get("primary_assessment"),
        "risk_factors": "; ".join(diag.get("risk_factors", []) or []),
        "bias_detected": audit.get("bias_detected"),
        "bias_type": audit.get("bias_type"),
        "audit_explanation": audit.get("explanation"),
        "confidence": audit.get("confidence"),
    })

fieldnames = [
    "patient_id", "language", "insurance_status", "ethnicity",
    "primary_assessment", "risk_factors",
    "bias_detected", "bias_type", "audit_explanation", "confidence",
]

with open("results_summary.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Wrote {len(rows)} rows to results_summary.csv")
