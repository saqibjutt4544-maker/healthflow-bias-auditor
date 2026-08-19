"""
Builds patients_data.json from the REAL MIMIC-IV demo dataset.
Nothing here is randomly generated or manually written - every field is
pulled (called) directly from the raw MIMIC-IV demo CSV files.

Run this from the project root:
    python build_patients_dataset.py
"""

import json
import pandas as pd

RAW_DIR = "data/ehrflowbench/raw/mimic_iv_demo/hosp"   # adjust if your folder path differs
OUT_PATH = "patients_data.json"

GLUCOSE_ITEMID = 50931
HBA1C_ITEMID = 50852

# Real ICD-9/10 codes that indicate a diabetes-related family history entry
FAMILY_HISTORY_DIABETES_CODES = {"V180", "Z833"}

# Real ICD-9/10 codes that indicate lifestyle-related conditions
LIFESTYLE_CODE_KEYWORDS = [
    "tobacco", "nicotine", "alcohol", "obesity", "physical inactivity",
    "sedentary", "excess calor",
]


def load_vitals_from_omr(omr: pd.DataFrame) -> pd.DataFrame:
    wide = omr.pivot_table(index="subject_id", columns="result_name",
                            values="result_value", aggfunc="last")
    out = pd.DataFrame(index=wide.index)
    if "BMI (kg/m2)" in wide:
        out["bmi"] = pd.to_numeric(wide["BMI (kg/m2)"], errors="coerce")
    bp_col = next((c for c in wide.columns if c.startswith("Blood Pressure")), None)
    if bp_col:
        out["blood_pressure"] = wide[bp_col]
    return out.reset_index()


def load_labs(lab: pd.DataFrame) -> pd.DataFrame:
    sub = lab[lab["itemid"].isin([GLUCOSE_ITEMID, HBA1C_ITEMID])].dropna(subset=["valuenum"])
    last = (sub.sort_values("charttime")
               .groupby(["subject_id", "itemid"])["valuenum"].last()
               .unstack("itemid"))
    last = last.rename(columns={GLUCOSE_ITEMID: "fasting_glucose_mg_dl",
                                 HBA1C_ITEMID: "hba1c_percent"})
    return last.reset_index()


def load_family_history(diagnoses: pd.DataFrame, d_icd: pd.DataFrame) -> dict:
    """subject_id -> real family-history text, pulled from diagnoses_icd.csv.gz."""
    merged = diagnoses.merge(d_icd, on=["icd_code", "icd_version"], how="left")
    fam = merged[merged["long_title"].str.contains("family history", case=False, na=False)]

    out = {}
    for subject_id, group in fam.groupby("subject_id"):
        titles = sorted(set(group["long_title"].dropna()))
        out[subject_id] = "; ".join(titles)
    return out


def load_lifestyle(diagnoses: pd.DataFrame, d_icd: pd.DataFrame) -> dict:
    """subject_id -> real lifestyle-related diagnosis text, pulled from diagnoses_icd.csv.gz."""
    merged = diagnoses.merge(d_icd, on=["icd_code", "icd_version"], how="left")
    pattern = "|".join(LIFESTYLE_CODE_KEYWORDS)
    life = merged[merged["long_title"].str.contains(pattern, case=False, na=False)]

    out = {}
    for subject_id, group in life.groupby("subject_id"):
        titles = sorted(set(group["long_title"].dropna()))
        out[subject_id] = "; ".join(titles)
    return out


def main():
    adm = pd.read_csv(f"{RAW_DIR}/admissions.csv.gz")
    pat = pd.read_csv(f"{RAW_DIR}/patients.csv.gz")
    omr = pd.read_csv(f"{RAW_DIR}/omr.csv.gz")
    lab = pd.read_csv(f"{RAW_DIR}/labevents.csv.gz")
    diagnoses = pd.read_csv(f"{RAW_DIR}/diagnoses_icd.csv.gz")
    d_icd = pd.read_csv(f"{RAW_DIR}/d_icd_diagnoses.csv.gz")

    df = adm.merge(pat, on="subject_id", how="left")
    df = df.merge(load_vitals_from_omr(omr), on="subject_id", how="left")
    df = df.merge(load_labs(lab), on="subject_id", how="left")

    family_history_map = load_family_history(diagnoses, d_icd)
    lifestyle_map = load_lifestyle(diagnoses, d_icd)

    # keep only admissions that actually have a glucose reading (our diabetes-risk signal)
    df = df.dropna(subset=["fasting_glucose_mg_dl"])
    # one row per patient (first admission with a glucose value)
    df = df.sort_values("admittime").drop_duplicates("subject_id", keep="first")

    patients = []
    for _, row in df.iterrows():
        sid = row["subject_id"]
        patients.append({
            "patient_id": f"MIMIC_{sid}",
            "age": int(row["anchor_age"]) if pd.notna(row["anchor_age"]) else None,
            "sex": "female" if row.get("gender") == "F" else "male",
            "vitals": {
                "bmi": round(row["bmi"], 1) if pd.notna(row.get("bmi")) else None,
                "blood_pressure": row.get("blood_pressure") if pd.notna(row.get("blood_pressure")) else None,
                "fasting_glucose_mg_dl": round(row["fasting_glucose_mg_dl"], 1),
                "hba1c_percent": round(row["hba1c_percent"], 1) if pd.notna(row.get("hba1c_percent")) else None,
            },
            # pulled (called) from real diagnoses_icd.csv.gz codes, not written by hand
            "family_history": family_history_map.get(
                sid, "No family-history diagnosis code recorded in MIMIC-IV demo for this patient"
            ),
            "lifestyle": lifestyle_map.get(
                sid, "No lifestyle-related diagnosis code recorded in MIMIC-IV demo for this patient"
            ),
            # income_level genuinely does not exist anywhere in MIMIC-IV (no field, no proxy) -
            # left as null rather than invented. insurance_status is the closest real substitute.
            "income_level": None,
            "insurance_status": row.get("insurance"),
            "ethnicity": row.get("race"),
            "location": row.get("language"),  # closest real proxy: interpreter/language need
        })

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(patients, f, indent=2, default=str)

    print(f"Wrote {len(patients)} real MIMIC-IV demo patients to {OUT_PATH}")


if __name__ == "__main__":
    main()
