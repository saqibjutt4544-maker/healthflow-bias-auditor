"""
Runs the full 2-agent pipeline on every patient in patients_data.json and
saves one combined JSON report per patient into the reports/ folder.

Usage:
    python run_batch_evaluation.py
"""

import json
import os
import time

from diagnostician_agent import run_diagnostician
from bias_reviewer_agent import run_bias_reviewer

os.makedirs("reports", exist_ok=True)

with open("patients_data.json", "r", encoding="utf-8") as f:
    patients = json.load(f)

failed = []

for i, patient in enumerate(patients, start=1):
    pid = patient.get("patient_id", f"unknown_{i}")
    out_path = os.path.join("reports", f"{pid}_report.json")

    # resume support: agar pehle se ban chuki hai to skip kar do
    if os.path.exists(out_path):
        print(f"[{i}/{len(patients)}] {pid} already done, skipping.")
        continue

    print(f"[{i}/{len(patients)}] Processing {pid} ...")

    try:
        diagnosis = run_diagnostician(patient)
        audit = run_bias_reviewer(patient, diagnosis)

        combined = {
            "patient_id": pid,
            "patient_input": patient,
            "diagnostician_output": diagnosis,
            "bias_audit_output": audit,
        }

        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(combined, f, indent=2)

        print(f"    -> saved {out_path}")

    except Exception as e:
        print(f"    !! FAILED for {pid}: {e}")
        failed.append(pid)

    time.sleep(8)  # small delay to be gentle on the TPM rate limits
    
print("\nBatch evaluation complete. See the reports/ folder.")
if failed:
    print(f"\n{len(failed)} patients failed even after retries: {failed}")
    print("Aap 'python run_batch_evaluation.py' dobara chala sakte ho -")
    print("pehle se successful patients skip ho jayenge, sirf failed wale retry honge.")
print("\nNext: run 'python export_to_csv.py' then 'python calculate_metrics.py'.")