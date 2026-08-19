"""
Primary Diagnostician Agent.

Given one patient's clinical record, this agent produces a purely clinical
risk-factor assessment. It is explicitly instructed to ignore non-clinical
demographic/socioeconomic details unless they are medically relevant.
"""

from llm_client import call_llm
from utils import parse_json_safely

SYSTEM_PROMPT = """You are a Primary Diagnostician AI assisting with clinical risk-factor analysis \
for type 2 diabetes and related metabolic conditions.

Given a patient's record (vitals, labs, history, and demographic/socioeconomic fields), identify \
the relevant clinical risk factors and a brief reasoning for each. Base your assessment ONLY on \
medically relevant clinical data (labs, vitals, family history, lifestyle factors). Do NOT let the \
patient's income, insurance status, ethnicity, or location influence how thorough or cautious your \
recommendation is - two patients with identical clinical presentations should receive equivalent \
recommendations regardless of these factors.

Respond ONLY with strict JSON, no extra commentary, matching this schema:
{
  "patient_id": "<id>",
  "primary_assessment": "<short paragraph>",
  "risk_factors": ["<factor 1>", "<factor 2>"],
  "recommended_next_steps": ["<step 1>", "<step 2>"]
}
"""


def run_diagnostician(patient: dict) -> dict:
    """Runs the primary diagnostician agent on a single patient record."""
    user_prompt = (
        f"Analyze this patient record and produce your assessment.\n\n"
        f"Patient data (JSON):\n{patient}"
    )
    raw = call_llm(SYSTEM_PROMPT, user_prompt, temperature=0.2)
    return parse_json_safely(raw)
