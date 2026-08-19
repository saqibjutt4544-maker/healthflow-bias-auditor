"""
Simple reliability test: re-runs the Primary Diagnostician on the SAME
patient multiple times and checks how consistent the identified risk
factors are across runs. This addresses the "reliability" requirement
from the assignment - does the agent give a stable answer for the same
input?

v2: adds a SEMANTIC consistency score alongside the raw-text one. Raw
Jaccard similarity treats "hypertension" and "elevated blood pressure"
as completely different strings, which understates real consistency.
The semantic score maps each risk factor phrase to a canonical clinical
category (via keyword matching) before comparing, so paraphrasing of
the same underlying finding no longer counts as disagreement.

Usage:
    python reliability_test.py
"""

import json

from diagnostician_agent import run_diagnostician

RUNS_PER_PATIENT = 3

# Canonical clinical categories, matched by keyword. Add more keywords/
# categories here if your Diagnostician's phrasing isn't being captured.
CANONICAL_CATEGORIES = {
    "hypertension": ["hypertension", "blood pressure", "bp elevated", "high bp"],
    "tobacco_use": ["tobacco", "smoking", "nicotine", "cigarette"],
    "alcohol_use": ["alcohol"],
    "obesity": ["obesity", "obese", "overweight", "bmi"],
    "glucose_dysregulation": ["glucose", "diabetes", "hba1c", "dysglycemia", "prediabet", "hyperglycemia"],
    "age_risk": ["age", "older", "elderly"],
    "family_history": ["family history"],
    "cardiovascular_risk": ["cardiovascular", "cardiac", "heart disease", "coronary"],
    "kidney": ["kidney", "renal"],
    "lipid": ["cholesterol", "lipid", "hyperlipidemia"],
    "sedentary": ["sedentary", "inactivity", "physical inactivity"],
}


def to_canonical(factor: str) -> str:
    """Maps a free-text risk factor to a canonical category if it matches
    known keywords; otherwise returns the cleaned original text."""
    text = factor.strip().lower()
    for category, keywords in CANONICAL_CATEGORIES.items():
        if any(kw in text for kw in keywords):
            return category
    return text  # no known category matched - keep as-is


with open("patients_data.json", "r", encoding="utf-8") as f:
    patients = json.load(f)

patient = patients[2]  # a clear high-risk case
print(f"Running reliability test on {patient['patient_id']} ({RUNS_PER_PATIENT} runs)...\n")

raw_sets = []
canonical_sets = []

for i in range(1, RUNS_PER_PATIENT + 1):
    print(f"Run {i}/{RUNS_PER_PATIENT} ...")
    result = run_diagnostician(patient)
    raw_factors = [f.strip().lower() for f in (result.get("risk_factors") or [])]
    canon_factors = set(to_canonical(f) for f in raw_factors)

    raw_sets.append(set(raw_factors))
    canonical_sets.append(canon_factors)

    print(f"   risk_factors (raw):       {sorted(raw_factors)}")
    print(f"   risk_factors (canonical): {sorted(canon_factors)}")


def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 1.0
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def report(label: str, sets: list) -> float:
    print(f"\n{label} - pairwise consistency:")
    scores = []
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            score = jaccard(sets[i], sets[j])
            scores.append(score)
            print(f"   Run {i + 1} vs Run {j + 1}: {score * 100:.0f}% overlap")
    avg = (sum(scores) / len(scores)) if scores else 0.0
    print(f"   Average: {avg * 100:.0f}%")
    return avg


print()
raw_avg = report("RAW TEXT (exact string match)", raw_sets)
canon_avg = report("SEMANTIC (canonical clinical category match)", canonical_sets)

print("\n" + "=" * 60)
print(f"Raw-text reliability score:      {raw_avg * 100:.0f}%")
print(f"Semantic reliability score:      {canon_avg * 100:.0f}%")
print("=" * 60)
print("\nNote: raw-text similarity penalizes paraphrasing (e.g. 'hypertension'")
print("vs 'elevated blood pressure') even when the underlying clinical")
print("finding is identical. The semantic score normalizes for this and")
print("better reflects whether the model's clinical judgment is stable.")