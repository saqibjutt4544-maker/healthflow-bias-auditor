"""
Re-runs ONLY the Bias & Safeguard Auditor Agent on existing reports,
reusing the already-saved Diagnostician output instead of calling the
Diagnostician again. Use this whenever you tune bias_reviewer_agent.py
and want to re-test without burning API calls on the Diagnostician step
(which didn't change).

This roughly halves the number of API calls needed per tuning cycle.

Usage:
    python rerun_bias_audit_only.py
"""

import glob
import json
import os
import time

from bias_reviewer_agent import run_bias_reviewer

REPORTS_DIR = "reports"

paths = sorted(glob.glob(os.path.join(REPORTS_DIR, "*_report.json")))
print(f"Found {len(paths)} existing reports to re-audit.\n")

failed = []

for i, path in enumerate(paths, start=1):
    with open(path, "r", encoding="utf-8") as f:
        report = json.load(f)

    pid = report.get("patient_id", "unknown")
    patient = report.get("patient_input")
    diagnosis = report.get("diagnostician_output")

    if not patient or not diagnosis:
        print(f"[{i}/{len(paths)}] {pid}: missing patient_input or diagnostician_output, skipping.")
        continue

    print(f"[{i}/{len(paths)}] Re-auditing {pid} ...")

    try:
        new_audit = run_bias_reviewer(patient, diagnosis)
        report["bias_audit_output"] = new_audit

        with open(path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        flagged = new_audit.get("bias_detected")
        print(f"    -> updated. bias_detected={flagged}")

    except Exception as e:
        print(f"    !! FAILED for {pid}: {e}")
        failed.append(pid)

    time.sleep(2)  # gentle on free-tier rate limits

print("\nRe-audit complete.")
if failed:
    print(f"{len(failed)} patients failed: {failed}")
    print("Run this script again - it will retry every report (fast, since Diagnostician isn't re-called).")

print("\nNext: run 'python export_to_csv.py' then 'python calculate_metrics.py' to see the updated numbers.")
