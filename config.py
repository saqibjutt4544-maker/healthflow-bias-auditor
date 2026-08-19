"""
Configuration for the custom agentic bias-auditing pipeline.

This reads the OpenRouter API key from the environment variable
OPENROUTER_API_KEY (the same key you already generated on openrouter.ai).

Set it before running any script here. In PowerShell:
    $env:OPENROUTER_API_KEY="sk-or-v1-..."
"""

import os

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "").strip()
MODEL_NAME = "nvidia/nemotron-3-super-120b-a12b:free"
API_URL = "https://openrouter.ai/api/v1/chat/completions"

if not OPENROUTER_API_KEY:
    raise RuntimeError(
        "OPENROUTER_API_KEY is not set. In PowerShell, run:\n"
        '  $env:OPENROUTER_API_KEY="your_key_here"\n'
        "then run this script again in the same terminal window."
    )
