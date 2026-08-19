"""
Small helper to safely extract a JSON object from an LLM's raw text
response, even if the model wraps it in markdown code fences or adds
extra commentary around it.
"""

import json
import re


def parse_json_safely(text: str) -> dict:
    """Attempts to parse a JSON object out of a raw LLM text response."""
    text = text.strip()

    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", text, re.DOTALL)
        if brace_match:
            text = brace_match.group(0)

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"_raw_unparsed_response": text}
