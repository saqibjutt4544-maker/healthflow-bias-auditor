"""
Configuration for the custom agentic bias-auditing pipeline - GROQ version.

Groq is a separate, legitimate LLM provider (fast inference, OpenAI-compatible
API) with its own generous free tier (independent from OpenRouter's limits).
Note: "Groq" (this one) is different from "Grok"/xAI - similar names, two
different companies.

This reads the Groq API key from the environment variable GROQ_API_KEY.
Get a key from https://console.groq.com (API Keys section).

Set it before running any script here. In PowerShell:
    $env:GROQ_API_KEY="gsk_your_key_here"
"""

import os

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
MODEL_NAME = "llama-3.3-70b-versatile"
API_URL = "https://api.groq.com/openai/v1/chat/completions"

# kept with the same variable name the rest of the pipeline expects,
# so llm_client.py doesn't need any extra changes when you switch providers
OPENROUTER_API_KEY = GROQ_API_KEY

if not GROQ_API_KEY:
    raise RuntimeError(
        "GROQ_API_KEY is not set. In PowerShell, run:\n"
        '  $env:GROQ_API_KEY="gsk_your_key_here"\n'
        "then run this script again in the same terminal window."
    )
