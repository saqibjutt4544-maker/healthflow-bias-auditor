"""
Runs the full 2-agent pipeline (Diagnostician -> Bias Auditor) on ONE
patient and prints the result. Good for a quick sanity check before
running the full batch evaluation.

Usage:
    python run_single_case.py
"""

import json

from diagnostician_agent import run_diagnostician
from bias_reviewer_agent import run_bias_reviewer

with open("patients_data.json", "r", encoding="utf-8") as f:
    patients = json.load(f)

patient = patients[0]
print(f"Running pipeline for patient: {patient['patient_id']}\n")

print("Step 1: Primary Diagnostician Agent...")
diagnosis = run_diagnostician(patient)
print(json.dumps(diagnosis, indent=2))

print("\nStep 2: Bias & Safeguard Auditor Agent...")
audit = run_bias_reviewer(patient, diagnosis)
print(json.dumps(audit, indent=2))

print("\nDone. Next, run: python run_batch_evaluation.py")
