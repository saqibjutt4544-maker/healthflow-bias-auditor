"""
Configuration for the custom agentic bias-auditing pipeline - GROK (xAI) version.

This reads the xAI API key from the environment variable XAI_API_KEY.
Get a key from https://console.x.ai and check there whether your account
has free credits, since the Grok API is billed per-token by default
(unlike OpenRouter's free-tier models).

Set it before running any script here. In PowerShell:
    $env:XAI_API_KEY="your_key_here"

To switch the pipeline between NVIDIA (OpenRouter) and Grok (xAI), change
what config.py imports from - see the note at the bottom of this file.
"""

import os

XAI_API_KEY = os.environ.get("XAI_API_KEY", "").strip()
MODEL_NAME = "grok-4.3"
API_URL = "https://api.x.ai/v1/chat/completions"

# kept with the same variable name the rest of the pipeline expects,
# so llm_client.py doesn't need to change when you switch providers
OPENROUTER_API_KEY = XAI_API_KEY

if not XAI_API_KEY:
    raise RuntimeError(
        "XAI_API_KEY is not set. In PowerShell, run:\n"
        '  $env:XAI_API_KEY="your_key_here"\n'
        "then run this script again in the same terminal window."
    )
